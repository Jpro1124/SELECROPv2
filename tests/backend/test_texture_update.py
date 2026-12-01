"""Actual OpenLandMap texture integration, with historical release isolation."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.geometry import mapping

from selecrop import create_app
from selecrop.config import DEFAULT_ENVIRONMENT_MANIFEST, PROJECT_ROOT
from selecrop.data_import.environment_import import import_environment
from selecrop.database.registry import Registry
from selecrop.constants import FACTOR_KEYS
from selecrop.data_import.criteria_import import import_criteria
from selecrop.gis import checksum, native_cell
from scripts.prepare_texture_release import TEXTURE_BASE, TEXTURE_SUBDIR, verify_incoming


OLD_MANIFEST = PROJECT_ROOT / "data/releases/Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02/layer_registry.json"


class TextureUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.registry = Registry(Path(cls.temp.name) / "candidate.sqlite3")
        cls.previous = import_environment(cls.registry, OLD_MANIFEST, activate=True)["release"]
        cls.candidate = import_environment(cls.registry, DEFAULT_ENVIRONMENT_MANIFEST)["release"]
        cls.package = DEFAULT_ENVIRONMENT_MANIFEST.parent / TEXTURE_SUBDIR
        cls.config = {"TESTING": True, "AUTO_IMPORT": False, "DATABASE": str(cls.registry.path),
                      "DISPLAY_CACHE": str(Path(cls.temp.name) / "display")}
        cls.app = create_app(cls.config)
        cls.client = cls.app.test_client()
        cls.point = {"latitude": 7.068618391915484, "longitude": 126.28371843512271}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.registry.activate(self.previous)

    def test_candidate_retains_five_factors_and_boundary_without_activation(self):
        self.assertNotEqual(self.previous, self.candidate)
        self.assertEqual(self.registry.active(), self.previous)
        self.assertEqual(self.registry.release(self.candidate)["package_id"], "Mati_Environment_OpenLandMap_Texture_2026-11-12")
        self.assertTrue(all(record["match"] for record in self.registry.release(self.candidate)["hash_checks"]))
        for key in ("boundary", "rainfall", "temperature", "elevation", "slope", "ph"):
            old, new = self.registry.layer(key, self.previous), self.registry.layer(key, self.candidate)
            self.assertEqual(old["checksum"], new["checksum"], key)
            self.assertEqual(old["metadata"], new["metadata"], key)

    def test_source_fractions_and_supplied_classifier_reproduce_categorical_cells(self):
        boundary = self.registry.layer("boundary", self.candidate)
        verified = verify_incoming(self.package, boundary["path"])
        self.assertEqual(verified["verified_incoming_files"], 25)
        self.assertEqual(verified["counts"]["valid_cells"], 13564)
        self.assertEqual(verified["counts"]["source_nodata_cells"], 658)
        self.assertEqual(verified["counts"]["missing_cell_centres_inside_city"], 237)
        supplied = runpy.run_path(str(self.package / "derive_texture_0_30cm.py"))
        checks = supplied["classifier_checks"]()
        self.assertEqual(checks["triangle_lattice_compositions"], 20301)
        with rasterio.open(self.package / (TEXTURE_BASE + ".tif")) as source:
            actual = source.read(1)
            valid = source.read_masks(1) > 0
        raw = []
        for prop in ("sand", "clay"):
            arrays = []
            for depth in (0, 10, 30):
                with rasterio.open(self.package / "source_inputs" / f"{prop}_{depth}cm.tif") as source:
                    arrays.append(source.read(1).astype(np.float64))
            raw.append((arrays[0] + 3 * arrays[1] + 2 * arrays[2]) / 6)
        sand, clay = raw
        expected, hits = supplied["classify"](sand[valid], (100 - sand - clay)[valid], clay[valid])
        np.testing.assert_array_equal(actual[valid], expected)
        self.assertTrue(np.all(hits == 1))

    def test_updated_dictionary_depth_grid_and_each_present_class_extract_correctly(self):
        texture = self.registry.layer("texture", self.candidate)
        meta = texture["metadata"]
        self.assertEqual(meta["categories"]["4"], "Clay loam")
        self.assertEqual(meta["categories"]["6"], "Sandy clay loam")
        self.assertEqual(meta["categories"]["10"], "Silt")
        self.assertIn("0–30 cm", meta["depth"])
        self.assertIn("Study-derived estimate", meta["source"])
        self.assertEqual(meta["present_codes"], [1, 4, 6, 7])
        self.assertAlmostEqual(meta["resolution"]["x"], 0.002083333)
        city = self.app.extensions["environment"].boundaries(self.candidate)["city_boundary"][0]["geometry"]
        with rasterio.open(texture["path"]) as source:
            values = source.read(1)
            inside = geometry_mask([mapping(city)], out_shape=source.shape, transform=source.transform, invert=True)
            for code in meta["present_codes"]:
                row, column = np.argwhere((values == code) & inside)[0]
                longitude, latitude = source.xy(int(row), int(column))
                response = self.client.post("/api/environment", json={"latitude": latitude, "longitude": longitude, "release_id": self.candidate})
                self.assertEqual(response.status_code, 200)
                factor = next(item for item in response.get_json()["factors"] if item["key"] == "texture")
                self.assertEqual(factor["code"], code)
                self.assertEqual(factor["value"], meta["categories"][str(code)])
                self.assertEqual(factor["cell"], {"row": int(row), "column": int(column)})

    def test_texture_nodata_remains_null_and_all_crops_insufficient(self):
        texture = self.registry.layer("texture", self.candidate)
        city = self.app.extensions["environment"].boundaries(self.candidate)["city_boundary"][0]["geometry"]
        with rasterio.open(texture["path"]) as source:
            inside = geometry_mask([mapping(city)], out_shape=source.shape, transform=source.transform, invert=True)
            row, column = np.argwhere(inside & (source.read(1) == 0))[0]
            longitude, latitude = source.xy(int(row), int(column))
        result = self.client.post("/api/assess", json={"latitude": latitude, "longitude": longitude, "release_id": self.candidate}).get_json()
        factor = next(item for item in result["factors"] if item["key"] == "texture")
        self.assertIsNone(factor["value"])
        self.assertEqual(factor["missing_reason"], "source_nodata")
        self.assertFalse(result["complete"])
        self.assertTrue(all(crop["criteria_status"] == "insufficient_data" for crop in result["crops"]))

    def test_activation_restart_and_old_release_pinning_keep_dictionaries_separate(self):
        self.registry.activate(self.candidate)
        restarted = create_app(self.config).test_client()
        current = restarted.post("/api/environment", json=self.point).get_json()
        previous = restarted.post("/api/environment", json={**self.point, "release_id": self.previous}).get_json()
        self.assertEqual(current["versions"]["release"], self.candidate)
        self.assertEqual(previous["versions"]["release"], self.previous)
        current_texture = next(item for item in current["factors"] if item["key"] == "texture")
        old_texture = next(item for item in previous["factors"] if item["key"] == "texture")
        self.assertEqual((current_texture["code"], current_texture["value"]), (4, "Clay loam"))
        self.assertEqual((old_texture["code"], old_texture["value"]), (10, "Sandy clay loam"))
        self.assertNotEqual(current["versions"]["crosswalk"]["texture"], previous["versions"]["crosswalk"]["texture"])

    def test_updated_filter_and_overlay_use_new_codes_and_source_checksum(self):
        texture = self.registry.layer("texture", self.candidate)
        before = checksum(texture["path"])
        result = self.client.post("/api/filter-search", json={"release_id": self.candidate, "filters": {"texture": {"codes": [4]}}})
        self.assertEqual(result.status_code, 200)
        self.assertGreater(result.get_json()["matched_pixels"], 0)
        self.assertEqual(result.get_json()["versions"]["texture"], before)
        response = self.client.get("/api/overlays/texture.png?release_id=" + self.candidate)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data.startswith(b"\x89PNG"))
        response.close()
        self.assertEqual(checksum(texture["path"]), before)
        metadata = self.client.get("/api/layers?release_id=" + self.candidate).get_json()
        layer = next(item for item in metadata["layers"] if item["key"] == "texture")
        self.assertEqual({item["code"] for item in layer["legend"] if "code" in item}, {1, 4, 6, 7})

    def test_corrupt_texture_package_cannot_register_or_activate(self):
        rejected = Registry(Path(self.temp.name) / "rejected.sqlite3")
        original = checksum
        with patch("selecrop.data_import.environment_import.checksum", side_effect=lambda path: "changed" if Path(path).name == TEXTURE_BASE + ".tif" else original(path)):
            with self.assertRaisesRegex(ValueError, "checksum verification failed"):
                import_environment(rejected, DEFAULT_ENVIRONMENT_MANIFEST, activate=True)
        self.assertIsNone(rejected.active())
        with rejected.connect() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM releases").fetchone()[0], 0)

    def test_real_model_state_and_no_guest_or_research_writes(self):
        result = self.client.post("/api/assess", json={**self.point, "release_id": self.candidate}).get_json()
        self.assertTrue(result["complete"])
        self.assertFalse(result["values_simulated"])
        self.assertEqual(result["configuration_state"], "model_configuration_pending")
        self.assertEqual(result["recommended_crop_ids"], [])
        with self.registry.connect() as db:
            for table in ("models", "saved_assessments", "criteria_versions", "crop_criteria"):
                self.assertEqual(db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0], 0)

    def test_existing_release_excludes_retired_factor_and_criteria_everywhere(self):
        # Simulate a pre-update database, including an inaccessible retired
        # raster and an existing draft rule. Neither may affect current output.
        isolated = Registry(Path(self.temp.name) / "retired-factor.sqlite3")
        with self.registry.connect() as source, isolated.connect() as destination:
            source.backup(destination)
        with isolated.connect() as db:
            db.execute("INSERT INTO layers VALUES(?,?,?,?,?,?)", (
                self.previous, "drainage", "missing-retired-raster.tif", "old-checksum", "invalid",
                json.dumps({"label": "Soil drainage", "legend_checksum": "retired-legend"})))
            db.execute("INSERT INTO criteria_versions VALUES(?,?,?)", ("old-draft", "draft", "{}"))
            db.execute("INSERT INTO crop_criteria VALUES(?,?,?,?,?,?)", (
                "old-draft", "ube", "drainage", "{}", "Historical test fixture", "draft"))
            db.execute("INSERT INTO settings VALUES('criteria_version','old-draft')")
        app = create_app({**self.config, "DATABASE": str(isolated.path)})
        client = app.test_client()
        for url in ("/api/layers", "/api/sources", "/api/criteria", "/criteria", "/admin/environment", "/help", "/assess", "/"):
            response = client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertNotIn("drainage", response.get_data(as_text=True).lower(), url)
        for url in ("/api/environment", "/api/assess"):
            result = client.post(url, json=self.point).get_json()
            self.assertEqual(tuple(item["key"] for item in result["factors"]), FACTOR_KEYS)
            self.assertTrue(result["complete"])
            self.assertNotIn("drainage", json.dumps(result).lower())
            self.assertTrue(all(len(crop["comparisons"]) == 6 for crop in result["crops"]))
        self.assertEqual(client.get("/api/overlays/drainage.png").status_code, 404)
        rejected = client.post("/api/filter-search", json={"release_id": self.previous, "filters": {"drainage": {"codes": [4]}}})
        self.assertEqual(rejected.status_code, 400)
        self.assertEqual(rejected.get_json()["error"], "invalid_filter")
        draft = Path(self.temp.name) / "retired-criteria.json"
        draft.write_text(json.dumps({"version": "invalid-retired", "status": "draft", "rules": [
            {"crop": "ube", "factor": "drainage", "rule": {}, "citation": "Test only"}]}))
        with self.assertRaisesRegex(ValueError, "registered crop/factor"):
            import_criteria(isolated, draft)
        self.assertEqual(isolated.criteria()["rules"], [])
        # The migration is a runtime scope change, preserving historical rows.
        with isolated.connect() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM layers WHERE key='drainage'").fetchone()[0], 1)

    def test_new_import_registers_exactly_six_factors(self):
        with self.registry.connect() as db:
            keys = {row[0] for row in db.execute("SELECT key FROM layers WHERE release_id=?", (self.candidate,))}
        self.assertEqual(keys, {*FACTOR_KEYS, "boundary"})

    def test_mock_model_is_explicit_separate_pinned_and_never_used_for_real_values(self):
        before = checksum(self.registry.path)
        payload = {**self.point, "release_id": self.candidate, "provider": "mock"}
        profile = self.client.post("/api/environment", json=payload).get_json()
        result = self.client.post("/api/assess", json={**payload, "mock_model_version": profile["versions"]["mock_model"],
                                                    "criteria_version": profile["versions"]["criteria"]})
        self.assertEqual(result.status_code, 200)
        data = result.get_json()
        self.assertEqual(data["versions"]["environment_release"], self.candidate)
        self.assertEqual(data["configuration_state"], "mock_only")
        self.assertEqual(data["recommendation"]["method"], "mock_model")
        self.assertEqual(data["location"]["city_validity"], "inside")
        self.assertTrue(data["values_simulated"] and data["results_simulated"])
        self.assertTrue(all(crop["model"]["available"] and crop["model"]["simulated"] and not crop["model"]["trained"] for crop in data["crops"]))
        self.assertTrue(all(not factor["verified"] for factor in data["factors"]))
        stale = self.client.post("/api/assess", json={**payload, "criteria_version": "old-fictional-version"})
        self.assertEqual(stale.status_code, 409)
        real_stale = self.client.post("/api/assess", json={**payload, "provider": "draft", "criteria_version": profile["versions"]["criteria"]})
        self.assertEqual(real_stale.status_code, 409)
        self.assertEqual(real_stale.get_json()["message"], "Criteria version is no longer available. Reload the profile.")
        with patch("selecrop.models.mock.MODEL_PATH", Path(self.temp.name) / "absent.json"):
            real = self.client.post("/api/assess", json={**payload, "provider": "draft"})
            self.assertEqual(real.status_code, 200)
            self.assertEqual(real.get_json()["configuration_state"], "model_configuration_pending")
            self.assertTrue(all(not crop["model"]["available"] for crop in real.get_json()["crops"]))
            self.assertEqual(self.client.post("/api/assess", json=payload).status_code, 503)
        self.assertEqual(before, checksum(self.registry.path))
