"""Registered boundary checks and native-cell environmental extraction."""
from shapely.geometry import Point, mapping
import rasterio
from ..errors import AssessmentError
from ..gis import checksum, native_cell, read_boundaries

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
