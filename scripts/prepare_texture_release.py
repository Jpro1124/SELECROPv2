"""Prepare a self-contained candidate release with supplied OpenLandMap texture.

This command never imports, activates or edits an existing environmental release.
The incoming directory must be a safely extracted, checksum-listed package.
"""
import argparse
import csv
import json
from pathlib import Path
import shutil

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

from selecrop.gis import checksum, read_boundaries
from selecrop.data_import.environment_import import safe_path
from scripts.check_deployment import verify_bundle


TEXTURE_BASE = "Mati_Soil_Texture_OpenLandMap_Derived_0-30cm_AllOverlap"
PACKAGE_NAME = "Mati_Environment_OpenLandMap_Texture_2026-11-12"
TEXTURE_SUBDIR = "07_Soil_Texture/OpenLandMap_0-30cm_2026-11-12"


def verify_incoming(package, boundary):
    """Check originals, source arithmetic, categories, masks, grid and boundary.

    Coverage is independently checked again by the normal environmental importer.
    Reproducing the supplier's USDA classifier is a separate recorded local check.
    """
    package = Path(package).resolve()
    listed = []
    for line in (package / "SHA256SUMS_Derived_0-30cm.txt").read_text().splitlines():
        expected, relative = line.split(None, 1)
        path = safe_path(package, relative.strip())
        if len(expected) != 64 or path in listed or checksum(path) != expected:
            raise ValueError(f"Incoming checksum mismatch or duplicate: {relative}")
        listed.append(path)
    if not listed:
        raise ValueError("Empty incoming checksum list")
    actual = {path.resolve() for path in package.rglob("*") if path.is_file()
              and path.name != "SHA256SUMS_Derived_0-30cm.txt"}
    if actual != set(listed):
        raise ValueError("Every supplied input/support file must be checksum covered")
    report = json.loads((package / "Derivation_Validation.json").read_text())
    boundary_geojson = package / "Mati_City_Boundary.geojson"
    if checksum(boundary_geojson) != report["boundary_sha256"]:
        raise ValueError("Incoming boundary fingerprint mismatch")
    city = read_boundaries(boundary)["city_boundary"][0]["geometry"]
    supplied = unary_union([shape(feature["geometry"]) for feature in json.loads(boundary_geojson.read_text())["features"]])
    # GeoJSON decimal export can differ from GeoPackage doubles at roundoff.
    # Require the exact already-supplied canonical export and zero area change;
    # retain the registered GeoPackage for every runtime membership check.
    canonical = Path(boundary).with_name("Mati_City_Boundary.geojson")
    same_export = canonical.is_file() and checksum(canonical) == checksum(boundary_geojson)
    roundoff_equivalent = supplied.equals_exact(city, 1e-12, normalize=True) and supplied.symmetric_difference(city).area == 0
    if not supplied.equals(city) and not (same_export and roundoff_equivalent):
        raise ValueError("Incoming texture was clipped with a different city boundary")
    with (package / "OpenLandMap_Texture_Legend.csv").open(encoding="utf-8-sig", newline="") as stream:
        labels = {int(row["code"]): row["texture"] for row in csv.DictReader(stream)}
    if len(labels) != 12 or set(labels) != set(range(1, 13)) or any(not value for value in labels.values()):
        raise ValueError("Expected the supplied twelve-class OpenLandMap dictionary")
    main = package / (TEXTURE_BASE + ".tif")
    with rasterio.open(main) as source:
        if (source.count != 1 or source.dtypes != ("uint8",) or source.nodata != 0
                or source.crs.to_epsg() != 4326 or source.scales != (1.0,) or source.offsets != (0.0,)):
            raise ValueError("Unexpected categorical texture raster encoding")
        values, transform, crs = source.read(1), source.transform, source.crs
        valid = source.read_masks(1) > 0
        tags = source.tags()
        if list(source.shape) != report["shape_rows_columns"] or not np.allclose(list(transform)[:6], report["transform"], atol=1e-12, rtol=0):
            raise ValueError("Incoming grid differs from its validation record")
        if tags.get("DEPTH_INTERVAL_CM") != "0-30" or not set(np.unique(values[valid])).issubset(labels):
            raise ValueError("Unknown texture depth or categorical code")
        inside = geometry_mask([mapping(city)], out_shape=source.shape, transform=transform, invert=True)
        specification = {"crs": crs.to_string(), "crs_wkt": crs.to_wkt(), "width": source.width,
                         "height": source.height, "resolution": list(source.res), "nodata": source.nodata,
                         "source_tags": tags, "sha256": checksum(main)}
    inputs, masks = [], []
    for prop in ("sand", "clay"):
        for depth in (0, 10, 30):
            path = package / "source_inputs" / f"{prop}_{depth}cm.tif"
            if path not in listed:
                raise ValueError("A required source input is not checksum covered")
            with rasterio.open(path) as source:
                if source.crs != crs or source.transform != transform or source.shape != values.shape or source.nodata != 255 or source.count != 1:
                    raise ValueError("Fraction inputs must retain their co-registered original grid")
                inputs.append(source.read(1).astype(np.float64))
                masks.append(source.read_masks(1) > 0)
    raw = np.stack(inputs)
    available = np.all(masks, axis=0)
    sand, clay = raw[:3], raw[3:]
    silt = 100 - sand - clay
    physical = np.all((sand >= 0) & (sand <= 100) & (clay >= 0) & (clay <= 100) & (silt >= 0) & (silt <= 100), axis=0)
    weighted_sand = (sand[0] + 3 * sand[1] + 2 * sand[2]) / 6
    weighted_clay = (clay[0] + 3 * clay[1] + 2 * clay[2]) / 6
    means = np.stack([weighted_sand, 100 - weighted_sand - weighted_clay, weighted_clay])
    for suffix in ("_Mati_Coverage_Fraction.tif",):
        with rasterio.open(package / (TEXTURE_BASE + suffix)) as source:
            if source.crs != crs or source.transform != transform or source.shape != values.shape:
                raise ValueError("Coverage fraction grid mismatch")
            coverage = source.read(1, masked=True).filled(0)
    overlap = coverage > 0
    if not np.isfinite(coverage).all() or np.any((coverage < 0) | (coverage > 1)):
        raise ValueError("Invalid coverage fraction")
    expected_valid = overlap & available & physical
    if not np.array_equal(valid, expected_valid) or np.any(values[~valid] != 0):
        raise ValueError("Texture availability differs from original inputs; no gap filling is permitted")
    status = np.zeros(values.shape, dtype=np.uint8)
    status[overlap & ~available] = 2
    status[overlap & available & ~physical] = 3
    status[expected_valid] = 1
    for filename, expected in (("Mati_OpenLandMap_Derived_0-30cm_Data_Status.tif", status),
                               ("Mati_OpenLandMap_Derived_0-30cm_Sand_Silt_Clay_Percent.tif", means)):
        with rasterio.open(package / filename) as source:
            if source.crs != crs or source.transform != transform or source.shape != values.shape:
                raise ValueError("Supporting raster grid mismatch")
            got = source.read()
            if expected.ndim == 2 and (source.count != 1 or not np.array_equal(got[0], expected)):
                raise ValueError("QA status does not match source missing/invalid cells")
            if expected.ndim == 3 and (source.count != 3 or not np.allclose(got[:, valid], expected[:, valid], atol=4e-6, rtol=0)
                                       or not np.all(got[:, ~valid] == source.nodata)):
                raise ValueError("Depth-weighted fractions do not reproduce from the supplied inputs")
    counts = {"valid_cells": int(valid.sum()), "overlapping_cells": int(overlap.sum()),
              "source_nodata_cells": int((overlap & ~valid).sum()), "valid_centres_outside_mati": int((valid & ~inside).sum()),
              "missing_cell_centres_inside_city": int((inside & ~valid).sum()),
              "minimum": float(values[valid].min()), "maximum": float(values[valid].max())}
    expected_counts = report["counts"]
    if (counts["valid_cells"] != expected_counts["valid_estimates"] or counts["overlapping_cells"] != expected_counts["all_positive_overlap_cells"]
            or int((overlap & ~available).sum()) != expected_counts["required_source_nodata_within_overlap"]
            or int((overlap & available & ~physical).sum()) != expected_counts["invalid_composition_within_available_overlap"]
            or counts["valid_centres_outside_mati"] != expected_counts["valid_cell_centres_outside_mati"]):
        raise ValueError("Actual source/coverage counts differ from supplied audit")
    classes = {str(code): int((values == code).sum()) for code in np.unique(values[valid])}
    if classes != {str(item["code"]): item["valid_cells"] for item in report["class_counts"]}:
        raise ValueError("Actual class distribution differs from supplied audit")
    return {"verified_incoming_files": len(listed), "boundary_geometry_matches": True,
            "grid_and_source_arithmetic_verified": True, "counts": counts, "class_counts": classes,
            "specification": specification, "incoming_report": report}


def prepare_release(base_manifest, texture_package, output):
    base_manifest, texture_package, output = (Path(path).resolve() for path in (base_manifest, texture_package, output))
    project = Path(__file__).resolve().parent.parent
    release_root = project / "data/releases"
    if not output.is_relative_to(release_root) or output == release_root or output.exists():
        raise ValueError("Use a new, nonexistent directory inside data/releases; existing assets cannot be overwritten")
    required, baseline = verify_bundle(base_manifest)
    seed = json.loads(base_manifest.read_text())
    verified = verify_incoming(texture_package, safe_path(base_manifest.parent, seed["boundary"]["path"]))
    # Check all inputs before creating an output directory.
    output.mkdir(parents=True)
    for path in sorted(required):
        if path.name == "SHA256SUMS.txt":
            continue
        target = safe_path(output, path.relative_to(base_manifest.parent))
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    for path in texture_package.rglob("*"):
        if path.is_file():
            target = safe_path(output, Path(TEXTURE_SUBDIR) / path.relative_to(texture_package))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    archive = texture_package.with_suffix(".zip")
    provenance = {"base_package": baseline, "base_manifest_sha256": checksum(base_manifest),
                  "incoming_archive": archive.name, "incoming_archive_sha256": checksum(archive),
                  "replacement_factor": "texture", "other_factors": "unchanged source bytes",
                  "verification": verified}
    (output / "09_Documentation/Texture_Integration_2026-11-12.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    old_audit = seed.get("validation_record", "09_Documentation/Release_Validation_2026-11-02.json")
    audit = json.loads(safe_path(base_manifest.parent, old_audit).read_text())
    texture_path = f"{TEXTURE_SUBDIR}/{TEXTURE_BASE}.tif"
    reference = {"id": "soil_texture", "file": texture_path, **verified["counts"]}
    audit = {"release_date": "2026-11-12",
             "main_layers": [reference if item["id"] == "soil_texture" else item for item in audit["main_layers"]],
             "inherited_validation_record": old_audit,
             "integration_note": "Inherited six factors and boundary; texture has separately verified OpenLandMap v02 depth-derived source and legend. Historical supporting records remain clearly inherited.",
             "texture_validation": "09_Documentation/Texture_Integration_2026-11-12.json",
             "registration": "Candidate package; requires full environmental-import validation before registration"}
    audit_relative = "09_Documentation/Release_Validation_2026-11-12.json"
    safe_path(output, audit_relative).write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    texture = next(item for item in seed["layers"] if item["id"] == "soil_texture")
    texture.update(verified["specification"])
    texture.update(path=texture_path, coverage_fraction_path=f"{TEXTURE_SUBDIR}/{TEXTURE_BASE}_Mati_Coverage_Fraction.tif",
                   name="Soil texture", type="categorical", units="categorical code", period=None,
                   source_description=verified["specification"]["source_tags"]["SOURCE"] + "; " + verified["specification"]["source_tags"]["STATUS"],
                   depth_description="0–30 cm; study-derived depth average", active_by_default=True,
                   legend={"type": "categorical", "source_csv": f"{TEXTURE_SUBDIR}/OpenLandMap_Texture_Legend.csv", "label_column": "texture"})
    seed.update(dataset_release=PACKAGE_NAME, validation_record=audit_relative)
    (output / "layer_registry.json").write_text(json.dumps(seed, indent=2) + "\n", encoding="utf-8")
    (output / "README_RELEASE.md").write_text(
        "# Mati environmental collection — OpenLandMap texture update, 2026-11-12\n\n"
        "The active texture reference in layer_registry.json uses the supplied study-derived OpenLandMap v02 0–30 cm categorical raster and its own dictionary. "
        "It is a depth-weighted estimate from point-depth sand/clay inputs, not an official published OpenLandMap 0–30 cm layer or a field measurement. "
        "See 07_Soil_Texture/OpenLandMap_0-30cm_2026-11-12/README_Derived_0-30cm_Texture.md for assumptions and licence.\n\n"
        "The six other factors, boundary and degree-slope alternative retain their original numerical files. "
        "Copied HWSD texture artifacts, previous November 2 methods/audits/inventory and exact-boundary-vector soil attributes are inherited evidence, not this release's active texture source. "
        "The authoritative combined validation record is 09_Documentation/Release_Validation_2026-11-12.json. "
        "No crop criteria, model, thresholds or agricultural approval were created.\n", encoding="utf-8")
    sums = [checksum(path) + "  " + path.relative_to(output).as_posix()
            for path in sorted(output.rglob("*")) if path.is_file() and path.name != "SHA256SUMS.txt"]
    (output / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    _, bundle = verify_bundle(output / "layer_registry.json")
    return {"manifest": str(output / "layer_registry.json"), "bundle": bundle,
            "texture_counts": verified["counts"], "class_counts": verified["class_counts"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-manifest", required=True)
    parser.add_argument("--texture-package", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(prepare_release(args.base_manifest, args.texture_package, args.output), indent=2))


if __name__ == "__main__":
    main()
