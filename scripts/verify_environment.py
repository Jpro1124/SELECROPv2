"""Reproducible raw-file audit/reference, not QGIS or agronomic validation.

Run from the project root: python -m scripts.verify_environment
"""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from pyproj import Transformer
from shapely.geometry import mapping, Point
from selecrop import create_app
from selecrop.gis import project_geometry


def main():
    app = create_app()
    registry, environment, displays = (app.extensions[key] for key in ("registry", "environment", "displays"))
    release = registry.release()
    entries = {item["key"]: item for item in registry.layers()}
    city = environment.boundaries()["city_boundary"][0]["geometry"]

    def centre(key, row, column):
        with rasterio.open(entries[key]["path"]) as ds:
            x, y = ds.xy(row, column)
            longitude, latitude = Transformer.from_crs(ds.crs, 4326, always_xy=True).transform(x, y)
        return {"latitude": latitude, "longitude": longitude}

    def reference(coordinates, evidence):
        values = {}
        for key, item in entries.items():
            if key == "boundary":
                continue
            with rasterio.open(item["path"]) as ds:
                x, y = Transformer.from_crs(4326, ds.crs, always_xy=True).transform(coordinates["longitude"], coordinates["latitude"])
                sample = next(ds.sample([(x, y)], masked=True))[0]
                row, column = ds.index(x, y)
                valid = not np.ma.is_masked(sample) and np.isfinite(sample)
                values[key] = {"raw_value": float(sample) if valid else None, "row": row, "column": column,
                               "checksum": item["checksum"], "unit": item["metadata"]["unit"]}
        return {"coordinates": coordinates, "evidence": evidence, "factors": values}

    # Preserve the physical worked location: the all-overlap raster has a
    # different crop window, so its row/column must be read from the new grid.
    worked = {"latitude": 7.068618391915484, "longitude": 126.28371843512271}
    references = {"worked_ph": reference(worked, "Original Methods worked location: (5*49+10*50+15*51)/300 = 5.033333; indices recomputed in the active native grid, raw values independently sampled.")}
    assert abs(references["worked_ph"]["factors"]["ph"]["raw_value"] - (5*49+10*50+15*51)/300) < 1e-6
    for key in ("elevation", "slope"):
        with rasterio.open(entries[key]["path"]) as ds:
            data = ds.read(1, masked=True)
            candidates = np.argwhere((~np.ma.getmaskarray(data)) & (data.data == 0))
        for row, column in candidates:
            coordinates = centre(key, int(row), int(column))
            if city.covers(Point(coordinates["longitude"], coordinates["latitude"])):
                break
        else:
            raise AssertionError("No actual zero cell centre inside city")
        references["zero_" + key] = reference(coordinates, "First actual valid zero cell in native grid; no invented value.")
    with rasterio.open(entries["ph"]["path"]) as ds:
        data = ds.read(1, masked=True)
        native_city = project_geometry(city, 4326, ds.crs)
        inside = geometry_mask([mapping(native_city)], out_shape=data.shape, transform=ds.transform, invert=True)
        candidates = np.argwhere(inside & np.ma.getmaskarray(data))
    for row, column in candidates:
        coordinates = centre("ph", int(row), int(column))
        if city.boundary.distance(Point(coordinates["longitude"], coordinates["latitude"])) < .001:
            continue
        record = reference(coordinates, "Actual pH NoData cell centre inside city, other five raw factors available.")
        if all(item["raw_value"] is not None for key, item in record["factors"].items() if key != "ph"):
            references["missing_ph"] = record
            break
    assert "missing_ph" in references
    products = []
    for layer in displays.layers()["layers"]:
        path, specification, digest = displays.generate(layer["key"])
        public_spec = {key: value for key, value in specification.items() if key != "cache_key"}
        products.append({"key": layer["key"], "checksum": digest, **public_spec})
    audit = {"environment_release": release["id"], "audit": release, "layers": displays.layers()["layers"],
             "display_products": products, "reference_method": "Independent raw rasterio.sample, with supplied pH worked reference; no QGIS verification claimed."}
    Path("docs/environment_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    Path("docs/gis_reference.json").write_text(json.dumps({"release": release["id"], "points": references}, indent=2), encoding="utf-8")
    print(json.dumps({"release": release["id"], "reference_points": {key: item["coordinates"] for key, item in references.items()}, "display_products": len(products)}, indent=2))


if __name__ == "__main__":
    main()
