"""Raw cell extraction and administrative validation; no display-image sampling."""
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
from shapely import from_wkb, transform as transform_geometry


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
