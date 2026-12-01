"""Trusted local import: inspect originals, write versioned SQLite records only."""
import csv
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from pyproj import CRS, Transformer
from shapely.geometry import mapping
from shapely.ops import unary_union
from ..gis import checksum, read_boundaries, project_geometry
from .manifest_validation import normalize_manifest, validate_coverage

KEYS = {"annual_rainfall": "rainfall", "mean_annual_air_temperature": "temperature", "elevation": "elevation", "slope": "slope", "soil_ph": "ph", "soil_texture": "texture"}
COLORS = ["#edf8fb", "#b2e2e2", "#66c2a4", "#2ca25f", "#006d2c"]


def safe_path(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Asset path escapes the supplied kit")
    return path


def import_environment(registry, manifest, activate=False):
    manifest = Path(manifest).resolve()
    root = manifest.parent
    seed = json.loads(manifest.read_text(encoding="utf-8"))
    hashes = []
    for line in (root / "SHA256SUMS.txt").read_text().splitlines():
        if not line.strip():
            continue
        expected, relative = line.split(None, 1)
        path = safe_path(root, relative.strip())
        hashes.append({"file": relative.strip(), "match": path.is_file() and checksum(path) == expected})
    overlap = "layers" in seed and "dataset_release" in seed
    verified_hashes = {}
    if overlap:
        if not hashes or not all(item["match"] for item in hashes):
            raise ValueError("Updated release checksum verification failed")
        verified_hashes = {line.split(None, 1)[1].strip(): line.split(None, 1)[0]
                           for line in (root / "SHA256SUMS.txt").read_text().splitlines() if line.strip()}
        seed = normalize_manifest(seed, root, verified_hashes, safe_path)
    boundary_seed = seed["boundary"]
    boundary_path = safe_path(root, boundary_seed["path"])
    if checksum(boundary_path) != boundary_seed["sha256"]:
        raise ValueError("Boundary hash mismatch")
    boundaries = read_boundaries(boundary_path)
    if not overlap:
        with safe_path(root, "boundaries/Mati_Barangay_List.csv").open(encoding="utf-8-sig", newline="") as stream:
            listed = {(item["adm4_pcode"], item["adm4_name"]) for item in csv.DictReader(stream)}
        if listed != {(item["properties"]["adm4_pcode"], item["properties"]["adm4_name"]) for item in boundaries["barangays"]}:
            raise ValueError("Barangay list does not match boundary attributes")
    city = boundaries["city_boundary"][0]["geometry"]
    union = unary_union([item["geometry"] for item in boundaries["barangays"]])
    difference = city.symmetric_difference(union).area
    if difference > 1e-8:
        raise ValueError("City does not agree with barangay union")
    boundary_meta = {"label": "Mati administrative boundaries", "source": boundary_seed["source"], "crs": "EPSG:4326",
                     "type": "boundary", "city_features": 1, "barangays": 26, "barangay_name_field": "adm4_name",
                     "barangay_code_field": "adm4_pcode", "union_difference_degrees2": difference,
                     "area_km2": project_geometry(city, 4326, 32652).area / 1e6}
    records = [("boundary", str(boundary_path), checksum(boundary_path), "validated", boundary_meta)]
    coverage_cache = {}
    if not set(KEYS).issubset({layer["id"] for layer in seed["primary_layers"]}):
        raise ValueError("Expected all six required environmental factors")
    for layer in seed["primary_layers"]:
        if layer["id"] not in KEYS:
            continue
        key = KEYS[layer["id"]]
        path = safe_path(root, layer["path"])
        meta = {"label": layer["name"], "type": layer["type"], "unit": layer["units"], "source": layer["source_description"],
                "period": layer["period"], "depth": layer["depth_description"],
                "group": "Climate" if key in ("rainfall", "temperature") else "Terrain" if key in ("elevation", "slope") else "Soil"}
        status = "invalid"
        actual_hash = checksum(path) if path.is_file() else "missing"
        try:
            if actual_hash != layer["sha256"]:
                raise ValueError("Hash mismatch")
            if layer["value_conversion"] != {"scale": 1, "offset": 0}:
                raise ValueError("Prepared products must already be decoded")
            if key in ("rainfall", "temperature") and layer["period"] != {"start_year": 2001, "end_year": 2020}:
                raise ValueError("Wrong active climate baseline")
            if key == "slope" and layer["units"] != "percent":
                raise ValueError("Primary slope must be percent")
            with rasterio.open(path) as ds:
                expected = layer["dimensions"]
                if ds.count != 1 or ds.width != expected["width"] or ds.height != expected["height"] or ds.nodata != layer["nodata_reference"] or ds.dtypes[0] != layer["data_type_reference"]:
                    raise ValueError("Raster dimensions/dtype/NoData mismatch")
                if CRS.from_user_input(ds.crs) != CRS.from_user_input(layer["crs_reference_from_validation"]):
                    raise ValueError("Raster CRS mismatch")
                if not np.allclose(ds.res, [layer["native_resolution"]["x"], layer["native_resolution"]["y"]]) or ds.scales != (1.0,) or ds.offsets != (0.0,):
                    raise ValueError("Raster resolution/scaling mismatch")
                data = ds.read(1, masked=True)
                valid = ~np.ma.getmaskarray(data) & np.isfinite(data.data)
                native_city = project_geometry(city, 4326, ds.crs)
                inside = geometry_mask([mapping(native_city)], out_shape=data.shape, transform=ds.transform, invert=True)
                counts = {"valid_cells": int(valid.sum()), "city_cell_centres": int(inside.sum()),
                          "missing_inside_city": int((inside & ~valid).sum()), "valid_outside_city": int((valid & ~inside).sum())}
                reference = layer["reference_validation"]
                if overlap:
                    covered = validate_coverage(ds, native_city, layer, root, verified_hashes, safe_path, coverage_cache)
                    counts.update(overlapping_cells=int(covered.sum()), source_nodata_within_overlap=int((covered & ~valid).sum()),
                                  valid_outside_overlap=int((valid & ~covered).sum()))
                    if (counts["valid_outside_overlap"] or counts["valid_cells"] != reference["valid_cells"]
                            or counts["overlapping_cells"] != reference["overlapping_cells"]
                            or counts["source_nodata_within_overlap"] != reference["source_nodata_cells"]
                            or counts["valid_outside_city"] != reference["valid_centres_outside_mati"]):
                        raise ValueError("Overlap coverage differs from supplied audit")
                    meta.update(mask_policy="positive_area_overlap", coverage_checksum=verified_hashes[layer["coverage_fraction_path"]],
                                coverage_note="Whole native cells may cross the outline; sample points must be inside Mati. Genuine source gaps retained.")
                elif counts["valid_outside_city"] or counts["valid_cells"] != reference["valid_pixels"] or counts["missing_inside_city"] != reference["missing_cell_centres_inside_city"]:
                    raise ValueError("Coverage differs from supplied audit")
                values = data.data[valid]
                minimum, maximum = float(values.min()), float(values.max())
                if meta["type"] == "continuous" and not np.allclose([minimum, maximum], [layer["legend"]["reference_minimum"], layer["legend"]["reference_maximum"]]):
                    raise ValueError("Numeric range differs from supplied audit")
                meta.update(crs=ds.crs.to_string(), crs_wkt=ds.crs.to_wkt(), dimensions={"width": ds.width, "height": ds.height},
                            resolution={**layer["native_resolution"]}, nodata=ds.nodata, dtype=ds.dtypes[0], bounds=list(ds.bounds),
                            tags=ds.tags(), counts=counts, minimum=minimum, maximum=maximum, scale=1, offset=0)
                if meta["type"] == "categorical":
                    legend_path = safe_path(root, layer["legend"]["source_file"])
                    if not any(item["file"] == layer["legend"]["source_file"] and item["match"] for item in hashes):
                        raise ValueError("Legend hash mismatch")
                    with legend_path.open(encoding="utf-8-sig", newline="") as stream:
                        reader = csv.DictReader(stream)
                        label_column = layer["legend"].get("label_column", "class")
                        if label_column not in (reader.fieldnames or []) or "code" not in reader.fieldnames:
                            raise ValueError("Categorical legend code/label columns are missing")
                        categories = {}
                        for row in reader:
                            code = int(row["code"])
                            if code == ds.nodata:
                                continue
                            if str(code) in categories or not row[label_column].strip():
                                raise ValueError("Categorical legend codes must be unique with nonempty labels")
                            categories[str(code)] = row[label_column].strip()
                    present = sorted(int(item) for item in np.unique(values))
                    meta.update(categories=categories, legend_checksum=checksum(legend_path), present_codes=present)
                    meta["legend"] = [{"code": code, "label": categories.get(str(code), f"Unmapped code {code}"), "color": COLORS[index % len(COLORS)]} for index, code in enumerate(present)]
                else:
                    breaks = np.linspace(minimum, maximum, 6).tolist()
                    meta.update(display_breaks=breaks, breaks_method="five equal-width display intervals over valid source values; not crop criteria")
                    meta["legend"] = [{"label": f"{breaks[index]:.2f} – {breaks[index+1]:.2f}", "color": COLORS[index]} for index in range(5)]
                meta["legend"].append({"label": "No Data / unavailable", "color": "#a0a0a0"})
                meta["display_resampling"] = "nearest" if meta["type"] == "categorical" else "bilinear; nearest validity mask"
                status = "validated"
        except (ValueError, OSError, rasterio.errors.RasterioError) as error:
            meta["validation_error"] = str(error)
        records.append((key, str(path), actual_hash, status, meta))
    alternative = {"status": "unavailable", "units": "degrees", "use": "alternative slope only, not an additional factor"}
    try:
        alternative_path = safe_path(root, seed["alternative_slope"]["path"])
        if not any(item["file"] == seed["alternative_slope"]["path"] and item["match"] for item in hashes):
            raise ValueError("Alternative slope hash mismatch")
        percent_path = next(item[1] for item in records if item[0] == "slope")
        with rasterio.open(alternative_path) as degrees, rasterio.open(percent_path) as percent:
            if degrees.count != 1 or degrees.crs != percent.crs or degrees.transform != percent.transform or degrees.shape != percent.shape or degrees.nodata != -9999 or degrees.scales != (1.0,) or degrees.offsets != (0.0,):
                raise ValueError("Alternative slope grid differs from primary slope")
            degree_values, percent_values = degrees.read(1, masked=True), percent.read(1, masked=True)
            if not np.array_equal(np.ma.getmaskarray(degree_values), np.ma.getmaskarray(percent_values)) or not np.allclose(100*np.tan(np.deg2rad(degree_values.compressed().astype('float64'))), percent_values.compressed(), atol=2e-5, rtol=1e-6):
                raise ValueError("Alternative slope does not match degree-to-percent formula")
            alternative.update(status="validated", checksum=checksum(alternative_path), crs=degrees.crs.to_string(),
                               dimensions={"width": degrees.width, "height": degrees.height}, nodata=degrees.nodata,
                               minimum=float(degree_values.min()), maximum=float(degree_values.max()))
    except (ValueError, OSError, rasterio.errors.RasterioError):
        alternative["reason"] = "Alternative slope validation failed"
    identity = checksum(manifest) + "".join(record[2] + json.dumps(record[4], sort_keys=True) for record in records) + json.dumps(alternative, sort_keys=True)
    import hashlib
    release = "environment-" + hashlib.sha256(identity.encode()).hexdigest()[:16]
    report = {"package_id": seed["package_id"], "manifest_sha256": checksum(manifest), "hash_checks": hashes,
              "boundary": boundary_meta, "alternative_slope": alternative, "layer_status": {item[0]: item[3] for item in records}, "criteria": None, "purpose": "environmental integration, not production model activation"}
    if overlap and (any(item[3] != "validated" for item in records) or alternative["status"] != "validated"):
        errors = {item[0]: item[4].get("validation_error") for item in records if item[3] != "validated"}
        raise ValueError(f"Updated environment validation failed: {errors}; alternative: {alternative}")
    with registry.connect() as db:
        db.execute("INSERT OR IGNORE INTO releases(id,status,metadata) VALUES(?,?,?)", (release, "validated", json.dumps(report)))
        for key, path, sha, status, meta in records:
            db.execute("INSERT OR IGNORE INTO layers VALUES(?,?,?,?,?,?)", (release, key, path, sha, status, json.dumps(meta)))
            existing = db.execute("SELECT checksum,status,metadata FROM layers WHERE release_id=? AND key=?", (release, key)).fetchone()
            if existing["checksum"] != sha or existing["status"] != status or json.loads(existing["metadata"]) != meta:
                raise ValueError("Existing release metadata differs; asset paths were not updated")
            # A verified re-import can relocate identical originals without changing release identity.
            db.execute("UPDATE layers SET path=? WHERE release_id=? AND key=?", (path, release, key))
    if activate:
        registry.activate(release)
    return {"release": release, **report}
