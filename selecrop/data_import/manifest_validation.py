"""Adapter and independent coverage checks for the supplied all-overlap release."""
import json
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely import box, intersection, area
from shapely.geometry import mapping


def normalize_manifest(seed, root, verified_hashes, safe_path):
    """Adapt supplied metadata without rewriting the source manifest or pixels."""
    if seed.get("schema_version") != "1.0.0":
        raise ValueError("Unsupported all-overlap manifest schema")
    audit_path = seed.get("validation_record", "09_Documentation/Release_Validation_2026-11-02.json")
    if audit_path not in verified_hashes:
        raise ValueError("Release validation record is not checksum verified")
    audit = json.loads(safe_path(root, audit_path).read_text(encoding="utf-8"))
    references = {item["id"]: item for item in audit["main_layers"]}
    layers = {item["id"]: item for item in seed["layers"]}
    order = ("annual_rainfall", "mean_annual_air_temperature", "elevation", "slope_percent", "soil_ph", "soil_texture", "soil_drainage")
    if set(layers) != set(order) | {"slope_degrees"}:
        raise ValueError("Expected seven factors and the alternative degree slope")
    primary = []
    for key in order:
        item, reference = layers[key], references[key]
        if item["path"] != reference["file"] or verified_hashes.get(item["path"]) != item["sha256"]:
            raise ValueError("Main layer differs from verified release")
        legend = item["legend"]
        categorical = item["type"] == "categorical"
        period = {"start_year": 2001, "end_year": 2020} if item["period"] == "2001-2020" else None
        if key in order[:2] and period is None:
            raise ValueError("Wrong active climate baseline")
        primary.append({**item, "id": "slope" if key == "slope_percent" else key,
                        "source_description": item.get("source_description", item["source_tags"]["SOURCE"]),
                        "depth_description": item.get("depth_description", {"soil_ph": "0–30 cm", "soil_texture": "0–20 cm"}.get(key)),
                        "period": period, "value_conversion": {"scale": 1, "offset": 0},
                        "dimensions": {"width": item["width"], "height": item["height"]},
                        "nodata_reference": item["nodata"], "data_type_reference": "uint8" if categorical else "float32",
                        "crs_reference_from_validation": item["crs"],
                        "native_resolution": {"x": item["resolution"][0], "y": item["resolution"][1],
                                              "unit": "degrees" if item["crs"] == "EPSG:4326" else "metres"},
                        "reference_validation": reference,
                        "legend": {**legend, "source_file": legend.get("source_csv"),
                                   "reference_minimum": reference["minimum"], "reference_maximum": reference["maximum"]}})
    boundary = seed["boundary"]
    return {"package_id": seed["dataset_release"], "primary_layers": primary,
            "boundary": {**boundary, "sha256": verified_hashes[boundary["path"]],
                         "source": "Supplied HDX v03 Mati boundary, PH1102509; 26 barangays"},
            "alternative_slope": layers["slope_degrees"], "mask_policy": "positive_area_overlap"}


def validate_coverage(dataset, city, layer, root, verified_hashes, safe_path, cache):
    """Check geometry helpers against actual cell/polygon intersections, including fringe."""
    relative = layer["coverage_fraction_path"]
    path = safe_path(root, relative)
    if relative not in verified_hashes:
        raise ValueError("Coverage fraction is not checksum verified")
    with rasterio.open(path) as fractions:
        if (fractions.count != 1 or fractions.shape != dataset.shape or fractions.crs != dataset.crs
                or fractions.transform != dataset.transform):
            raise ValueError("Coverage fraction grid mismatch")
        values = fractions.read(1, masked=True).filled(0)
    if not np.isfinite(values).all() or np.any((values < 0) | (values > 1)):
        raise ValueError("Invalid coverage fraction values")
    grid = (dataset.crs.to_wkt(), dataset.transform, dataset.shape)
    if grid not in cache:
        centres = geometry_mask([mapping(city)], out_shape=dataset.shape, transform=dataset.transform, invert=True)
        edge = geometry_mask([mapping(city.boundary)], out_shape=dataset.shape, transform=dataset.transform,
                             invert=True, all_touched=True)
        expected = centres.astype(np.float32)
        rows, columns = np.nonzero(edge)
        x, y = rasterio.transform.xy(dataset.transform, rows, columns, offset="ul")
        cells = box(x, np.asarray(y) - dataset.res[1], np.asarray(x) + dataset.res[0], y)
        fractions = np.zeros(len(rows), dtype=np.float64)
        # Clip once per 128-cell tile: avoid intersecting each cell with all
        # 63,000+ coastline vertices on every fresh import.
        tiles = (rows // 128) * ((dataset.width + 127) // 128) + columns // 128
        for tile in np.unique(tiles):
            selected = tiles == tile
            local = cells[selected]
            bounds = box(np.min(np.asarray(x)[selected]), np.min(np.asarray(y)[selected]) - dataset.res[1],
                         np.max(np.asarray(x)[selected]) + dataset.res[0], np.max(np.asarray(y)[selected]))
            clipped = intersection(city, bounds)
            fractions[selected] = area(intersection(local, clipped)) / (dataset.res[0] * dataset.res[1])
        expected[rows, columns] = fractions
        cache[grid] = expected
    expected = cache[grid]
    # Supplied fractions differ by up to 0.0000532 on the projected terrain
    # grid. Require the exact positive-area mask and <0.01% cell-area error.
    if not np.array_equal(values > 0, expected > 0) or not np.allclose(values, expected, atol=1e-4, rtol=0):
        raise ValueError(f"Coverage fractions differ from independent polygon intersections "
                         f"(mask cells: {np.count_nonzero((values > 0) != (expected > 0))}, "
                         f"max fraction difference: {np.max(np.abs(values - expected))})")
    return values > 0
