"""Raw cell extraction and administrative validation; no display-image sampling."""
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
from shapely import from_wkb, transform as transform_geometry
from shapely.geometry import Point, mapping
from .services import AssessmentError


def checksum(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    return digest.hexdigest()


def project_geometry(geometry, source, target):
    transformer = Transformer.from_crs(source, target, always_xy=True)
    return transform_geometry(geometry, transformer.transform, interleaved=False)


def read_boundaries(path):
    # OGC standard GeoPackage binary header, followed by WKB; read-only SQLite.
    result = {}
    with closing(sqlite3.connect(Path(path).as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.row_factory = sqlite3.Row
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Boundary integrity check failed")
        schema = db.execute("SELECT table_name,column_name,srs_id FROM gpkg_geometry_columns").fetchall()
        for row in schema:
            table, column, crs = row
            if table not in ("city_boundary", "barangays"):
                continue
            if column != "geom" or crs != 4326:
                raise ValueError("Unexpected boundary schema/CRS")
            features = []
            for item in db.execute(f'SELECT * FROM "{table}"'):
                blob = item[column]
                if blob[:2] != b"GP" or blob[2] != 0 or blob[3] & 0x30:
                    raise ValueError("Unsupported or empty GeoPackage geometry")
                envelope = (blob[3] >> 1) & 7
                if envelope > 4:
                    raise ValueError("Invalid GeoPackage envelope")
                geometry = from_wkb(blob[8 + (0, 32, 48, 48, 64)[envelope]:])
                if geometry.is_empty or not geometry.is_valid or geometry.geom_type not in ("Polygon", "MultiPolygon"):
                    raise ValueError("Invalid administrative polygon")
                properties = {key: item[key] for key in item.keys() if key not in (column, "fid")}
                features.append({"geometry": geometry, "properties": properties})
            result[table] = features
    if len(result.get("city_boundary", [])) != 1 or len(result.get("barangays", [])) != 26:
        raise ValueError("Expected one city and 26 barangays")
    codes = [item["properties"]["adm4_pcode"] for item in result["barangays"]]
    if len(set(codes)) != 26 or any(not item["properties"].get("adm4_name") or item["properties"].get("adm3_pcode") != "PH1102509" for item in result["barangays"]):
        raise ValueError("Unexpected administrative names/codes")
    return result


def native_cell(path, longitude, latitude, metadata):
    with rasterio.open(path) as dataset:
        x, y = Transformer.from_crs("EPSG:4326", dataset.crs, always_xy=True).transform(longitude, latitude, errcheck=True)
        row, column = dataset.index(x, y)
        if row < 0 or column < 0 or row >= dataset.height or column >= dataset.width:
            return None, None, "outside_raster_coverage", None
        sample = dataset.read(1, window=rasterio.windows.Window(column, row, 1, 1), masked=True)[0, 0]
        if np.ma.is_masked(sample) or not np.isfinite(sample):
            return None, None, "source_nodata", {"row": row, "column": column}
        raw = float(sample)
        cell = {"row": row, "column": column}
        if metadata["type"] == "categorical":
            code = int(raw)
            label = metadata.get("categories", {}).get(str(code)) if raw == code else None
            return (label, code, None if label else "unmapped_category", cell)
        # Final supplied products have scale=1/offset=0, already decoded.
        return raw, None, None, cell


class Environment:
    def __init__(self, registry):
        self.registry = registry
        self._boundaries = {}

    def boundaries(self, release=None):
        release = self.registry.release(release)["id"]
        entry = self.registry.layer("boundary", release)
        try:
            intact = entry["status"] == "validated" and checksum(entry["path"]) == entry["checksum"]
        except OSError:
            intact = False
        if not intact:
            raise AssessmentError("asset_changed", "Registered boundary failed integrity verification.", 503)
        if release not in self._boundaries:
            self._boundaries[release] = read_boundaries(entry["path"])
        return self._boundaries[release]

    def location(self, coordinates, release=None):
        boundary = self.boundaries(release)
        point = Point(coordinates["longitude"], coordinates["latitude"])
        city = boundary["city_boundary"][0]["geometry"]
        if not city.covers(point):
            raise AssessmentError("outside_city", "This point is outside the validated Mati City boundary. Choose a point inside the outline.", 422)
        matches = sorted((item for item in boundary["barangays"] if item["geometry"].covers(point)), key=lambda item: item["properties"]["adm4_pcode"])
        properties = matches[0]["properties"] if matches else {}
        return {**coordinates, "label": properties.get("adm4_name", "Mati City"),
                "barangay": properties.get("adm4_name"), "barangay_code": properties.get("adm4_pcode"),
                "city_validity": "inside", "on_boundary": city.boundary.covers(point),
                "boundary_note": "Exact boundary-edge points are included (covers); shared barangay edges use the lowest administrative code."}

    def extract(self, coordinates, release=None):
        release = self.registry.release(release)["id"]
        location = self.location(coordinates, release)
        factors = []
        for item in self.registry.layers(release):
            if item["key"] == "boundary":
                continue
            meta = item["metadata"]
            value = code = cell = None
            reason = "asset_unavailable"
            if item["status"] == "validated":
                try:
                    if checksum(item["path"]) != item["checksum"]:
                        raise AssessmentError("asset_changed", "Registered environmental asset changed. Re-import it as a new release.", 503)
                    value, code, reason, cell = native_cell(item["path"], coordinates["longitude"], coordinates["latitude"], meta)
                except (rasterio.errors.RasterioError, OSError):
                    reason = "asset_unavailable"
            factors.append({"key": item["key"], "label": meta["label"], "group": meta["group"], "unit": meta["unit"],
                            "value": value, "code": code, "decoded_label": value if meta["type"] == "categorical" else None,
                            "available": reason is None, "missing_reason": reason, "source": meta["source"],
                            "version": item["checksum"], "verified": item["status"] == "validated",
                            "period": meta.get("period"), "depth": meta.get("depth"), "resolution": meta.get("resolution"),
                            "crs": meta.get("crs"), "cell": cell, "extraction_method": "native containing cell; no interpolation"})
        return location, factors

    def geojson(self, release=None):
        boundary = self.boundaries(release)
        return {key: {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": item["properties"], "geometry": mapping(item["geometry"])} for item in features]} for key, features in boundary.items()}
