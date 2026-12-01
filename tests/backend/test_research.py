"""Engineering fixtures only: these tests establish no agricultural validation."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, Polygon, box

from research.pipeline.criteria import factor_state, label_row, load_reviewed
from research.pipeline.data import (RESEARCH_FACTORS, UNITS, extract, geographic_split,
                                    grid_points, prepare_grids, snapshot, write_json)
from research.pipeline.__main__ import output_directory, read_run, save_rows, seal
from research.pipeline.train import assert_spatial_splits, eligible_partitions
from selecrop.constants import CROPS
from selecrop.gis import native_cell, project_geometry

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "data/crop_requirements/draft/manuscript_2026-12-01.json"


def engineering_criteria():
    """Artificial binary rule for classifier mechanics, never a crop requirement."""
    factors = {key: {"role": "required", "rule": {"kind": "range", "minimum": 0, "maximum": 100,
                "unit": UNITS[key], "include_minimum": True, "include_maximum": True}}
               for key in RESEARCH_FACTORS if key not in ("texture", "drainage")}
    factors["texture"] = {"role": "required", "rule": {"kind": "categories", "unit": UNITS["texture"],
                          "allowed_categories": ["fixture"], "crosswalk": {"fixture": "fixture"}}}
    factors["drainage"] = {"role": "advisory", "rule": None}
    return {"crops": {crop: copy.deepcopy(factors) for crop, _, _ in CROPS}}


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_supplied_draft_cannot_generate_labels(self):
        with self.assertRaisesRegex(ValueError, "agricultural review"):
            load_reviewed(DRAFT, {})
        draft = json.loads(DRAFT.read_text())
        self.assertEqual(draft["crops"]["robusta"]["temperature"]["rule"]["maximum"], 20.5)
        self.assertIsNone(draft["crops"]["cacao"]["texture"]["rule"]["crosswalk"]["Heavy clay"])
        for factors in draft["crops"].values():
            self.assertEqual(set(factors), set(RESEARCH_FACTORS))
            self.assertTrue(all(item["role"] == "pending" for item in factors.values()))

    def test_endpoint_and_zero_semantics(self):
        draft = json.loads(DRAFT.read_text())
        slope = draft["crops"]["cacao"]["slope"]["rule"]
        self.assertEqual(factor_state(0, None, slope), "pass")
        self.assertEqual(factor_state(8, None, slope), "fail")
        self.assertEqual(factor_state(-.1, None, slope), "fail")
        self.assertEqual(factor_state(None, "source_nodata", slope), "missing")
        self.assertEqual(factor_state(15, None, draft["crops"]["ube"]["slope"]["rule"]), "pass")

    def test_missing_required_overrides_known_failure_and_advisory_does_not(self):
        criteria = engineering_criteria()
        row = {key: 0 for key in RESEARCH_FACTORS}
        row.update(texture="fixture", drainage=None, drainage_missing_reason="source_nodata")
        self.assertEqual(label_row(row, criteria, "cacao")[0], "meets_all")
        row["rainfall"] = 101
        self.assertEqual(label_row(row, criteria, "cacao")[0], "fails_one_or_more")
        row.update(ph=None, ph_missing_reason="source_nodata")
        self.assertEqual(label_row(row, criteria, "cacao")[0], "insufficient_data")
        all_missing = {key: None for key in RESEARCH_FACTORS}
        self.assertTrue(all(label_row(all_missing, criteria, crop)[0] == "insufficient_data" for crop, _, _ in CROPS))

    def test_grid_reproducible_covers_clipped_cells_and_holes(self):
        projected = Polygon([(500000, 770000), (504500, 770000), (504500, 774500), (500000, 774500)],
                            holes=[[(501100, 771100), (501900, 771100), (501900, 771900), (501100, 771900)]])
        city = project_geometry(projected, 32652, 4326)
        points = grid_points(city, 1000, 42)
        self.assertEqual(points, grid_points(city, 1000, 42))
        self.assertEqual(len(points), len({row["point_id"] for row in points}))
        self.assertNotEqual(points, grid_points(city, 1000, 43))
        self.assertTrue(all(city.covers(Point(row["longitude"], row["latitude"])) for row in points))
        native = project_geometry(city, 4326, 32652)
        expected = {f"{col}:{row}" for col in range(499, 506) for row in range(769, 776)
                    if native.intersection(box(col * 1000, row * 1000, (col + 1) * 1000, (row + 1) * 1000)).area > 0}
        self.assertEqual({row["point_id"] for row in points}, expected)

    def test_spatial_blocks_never_cross_partitions(self):
        points = [{"point_id": str(i), "easting": i * 1000 + 100, "northing": 100} for i in range(40)]
        assignment = geographic_split(points, 1000, 5000, 42)
        self.assertEqual(len(assignment), 8)
        self.assertEqual({row["split"] for row in points}, {"train", "validation", "test"})
        assert_spatial_splits(points)
        points.append({**points[0], "point_id": "extra", "split": "test" if points[0]["split"] == "train" else "train"})
        with self.assertRaisesRegex(ValueError, "crosses partitions"):
            assert_spatial_splits(points)
        with self.assertRaisesRegex(ValueError, "integer multiple"):
            geographic_split(points, 1000, 1500)

    def test_extraction_matches_native_and_preserves_zero_nodata_unknown_categories(self):
        path = self.root / "fixture.tif"
        values = np.array([[0, -9999, 999]], dtype="float32")
        with rasterio.open(path, "w", driver="GTiff", width=3, height=1, count=1, dtype="float32",
                           crs="EPSG:4326", transform=from_origin(126, 7, .01, .01), nodata=-9999) as ds:
            ds.write(values, 1)
        layers = {key: {"path": str(path), "metadata": {"type": "categorical" if key in ("texture", "drainage") else "continuous",
                          "categories": {"0": "fixture"}}} for key in RESEARCH_FACTORS}
        points = [{"longitude": 126 + i * .01 + .005, "latitude": 6.995} for i in range(4)]
        extract(points, layers)
        self.assertEqual(points[0]["rainfall"], 0)
        self.assertIsNone(points[0]["rainfall_missing_reason"])
        self.assertEqual(points[0]["texture"], "fixture")
        self.assertEqual(points[1]["rainfall_missing_reason"], "source_nodata")
        self.assertIsNone(points[1]["rainfall"])
        self.assertEqual(points[2]["texture_missing_reason"], "unmapped_category")
        self.assertEqual(points[3]["rainfall_missing_reason"], "outside_raster_coverage")
        for point in points:
            value, _, reason, cell = native_cell(path, point["longitude"], point["latitude"], layers["rainfall"]["metadata"])
            self.assertEqual((point["rainfall"], point["rainfall_missing_reason"], point["rainfall_cell"]), (value, reason, cell))

    def test_run_hashes_reject_edits_and_outputs_cannot_overwrite_sources(self):
        rows = [{"point_id": "a", "block_id": "a", "split": "train", "rainfall": None}]
        save_rows(self.root, rows)
        write_json(self.root / "sources.json", {})
        seal(self.root, {"stage": "prepared", "sample_origin": "offline_random_grid", "rows": 1})
        self.assertEqual(read_run(self.root, "prepared")[0], rows)
        (self.root / "rows.jsonl").write_text("{}\n")
        with self.assertRaisesRegex(ValueError, "integrity failure"):
            read_run(self.root, "prepared")
        with self.assertRaisesRegex(ValueError, "new output directory"):
            output_directory(ROOT / "data")

    def test_one_class_and_crop_specific_insufficient_rows_block_training(self):
        rows = [{"split": split, "cacao_label": state} for split in ("train", "validation", "test")
                for state in ("meets_all", "fails_one_or_more", "insufficient_data")]
        self.assertTrue(all(len(subset) == 2 for subset in eligible_partitions(rows, "cacao").values()))
        rows[0]["cacao_label"] = "insufficient_data"
        with self.assertRaisesRegex(ValueError, "both classes"):
            eligible_partitions(rows, "cacao")

    def test_reviewed_contract_still_rejects_pending_roles_and_unmapped_categories(self):
        criteria = engineering_criteria()
        criteria.update(version="engineering-contract-only", status="reviewed",
                        review={key: "ENGINEERING FIXTURE ONLY" for key in ("reviewer", "qualification", "reviewed_on", "evidence")})
        layers = {key: {"metadata": {"type": "categorical" if key in ("texture", "drainage") else "continuous",
                                    "categories": {"1": "fixture"}}} for key in RESEARCH_FACTORS}
        path = self.root / "engineering-contract.json"
        write_json(path, criteria)
        self.assertEqual(load_reviewed(path, layers)["version"], "engineering-contract-only")
        criteria["crops"]["cacao"]["drainage"]["role"] = "pending"
        write_json(path, criteria)
        with self.assertRaisesRegex(ValueError, "Unresolved role"):
            load_reviewed(path, layers)
        criteria["crops"]["cacao"]["drainage"]["role"] = "advisory"
        criteria["crops"]["cacao"]["texture"]["rule"]["crosswalk"]["fixture"] = None
        write_json(path, criteria)
        with self.assertRaisesRegex(ValueError, "category crosswalk"):
            load_reviewed(path, layers)

    def test_prepared_grids_align_clip_and_preserve_zero_and_gaps(self):
        path = self.root / "fixture.tif"
        values = np.array([[0, -9999, 1], [1, 1, 1], [1, 1, 1]], dtype="float32")
        transform = from_origin(500000, 771000, 250, 250)
        with rasterio.open(path, "w", driver="GTiff", width=3, height=3, count=1, dtype="float32",
                           crs="EPSG:32652", transform=transform, nodata=-9999) as ds:
            ds.write(values, 1)
        layers = {key: {"path": str(path), "checksum": "engineering-fixture"} for key in RESEARCH_FACTORS}
        city = project_geometry(Polygon([(500000, 770250), (500750, 770250), (500750, 771000), (500000, 771000)],
                                      holes=[[(500010, 770260), (500240, 770260), (500240, 770490), (500010, 770490)]]), 32652, 4326)
        output = self.root / "prepared"
        prepare_grids(layers, city, output, 250)
        grids = []
        for key in RESEARCH_FACTORS:
            with rasterio.open(output / f"{key}.tif") as ds:
                self.assertEqual(ds.crs.to_epsg(), 32652)
                self.assertEqual(ds.res, (250, 250))
                self.assertEqual(ds.nodata, -9999)
                grids.append((ds.transform, ds.shape))
                samples = list(ds.sample([(500125, 770875), (500375, 770875), (500125, 770375)]))
                self.assertEqual([item[0] for item in samples], [0, -9999, -9999])
        self.assertTrue(all(grid == grids[0] for grid in grids))

    @unittest.skipUnless((ROOT / "data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/layer_registry.json").is_file(), "Supplied release required")
    def test_fresh_six_factor_registry_loads_research_drainage_without_mutation(self):
        from selecrop.config import DEFAULT_ENVIRONMENT_MANIFEST
        from selecrop.data_import.environment_import import import_environment
        from selecrop.database.registry import Registry
        from selecrop.gis import checksum
        registry = Registry(self.root / "registry.sqlite3")
        report = import_environment(registry, DEFAULT_ENVIRONMENT_MANIFEST)
        with registry.connect() as db:
            self.assertIsNone(db.execute("SELECT key FROM layers WHERE key='drainage'").fetchone())
        before = checksum(registry.path)
        layers, _, _ = snapshot(registry.path, report["release"], DEFAULT_ENVIRONMENT_MANIFEST)
        self.assertEqual(set(layers), set((*RESEARCH_FACTORS, "boundary")))
        self.assertEqual(layers["drainage"]["metadata"]["categories"]["4"], "Moderately well drained")
        self.assertEqual(before, checksum(registry.path))
        with self.assertRaisesRegex(ValueError, "explicit validated"):
            snapshot(registry.path, "missing", DEFAULT_ENVIRONMENT_MANIFEST)

    @unittest.skipUnless(importlib.util.find_spec("sklearn"), "Optional research dependencies required")
    def test_nine_engineering_candidates_roundtrip_and_preprocessing_fits_training_only(self):
        import joblib
        from research.pipeline.train import train
        criteria = engineering_criteria()
        rows = []
        for split_index, split in enumerate(("train", "validation", "test")):
            for i in range(20):
                row = {key: float(i * 10 + split_index) for key in RESEARCH_FACTORS}
                row.update(point_id=f"{split}:{i}", block_id=split, split=split, texture="fixture", drainage=None)
                for crop, _, _ in CROPS:
                    row[f"{crop}_label"] = label_row(row, criteria, crop)[0]
                rows.append(row)
        report = train(rows, criteria, self.root)
        self.assertEqual(len(list(self.root.glob("*.joblib"))), 12)
        for crop, _, _ in CROPS:
            item = report["crops"][crop]
            self.assertEqual(len(item["candidates"]), 3)
            selected = joblib.load(self.root / item["selected_file"])
            expected_mean = np.mean([row["rainfall"] for row in rows if row["split"] == "train"])
            self.assertEqual(selected.named_steps["preprocessing"].named_transformers_["numeric"].mean_[0], expected_mean)
            sample = np.array([[rows[0][key] for key in item["features"]]], dtype=object)
            self.assertIn(selected.predict(sample)[0], (0, 1))
            for candidate in item["candidates"].values():
                self.assertEqual(candidate["test"]["confusion_order"], ["fails_one_or_more", "meets_all"])
                self.assertEqual(np.array(candidate["test"]["confusion_matrix"]).sum(), 20)


if __name__ == "__main__":
    unittest.main()
