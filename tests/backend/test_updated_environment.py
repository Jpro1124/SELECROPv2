"""Integration checks for the actual updated ZIP and a fresh database/cache."""
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from pyproj import Transformer
from shapely.geometry import box, mapping
from werkzeug.serving import make_server
from selecrop import create_app
from selecrop.gis import checksum, native_cell, project_geometry
from selecrop.data_import.environment_import import import_environment
from selecrop.database.registry import Registry


class UpdatedEnvironmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.config = {"TESTING": True, "DATABASE": str(Path(cls.temp.name) / "fresh.sqlite3"),
                      "ENVIRONMENT_MANIFEST": str(Path("data/releases/Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02/layer_registry.json").resolve()),
                      "DISPLAY_CACHE": str(Path(cls.temp.name) / "empty-display")}
        cls.app = create_app(cls.config)
        cls.client = cls.app.test_client()
        cls.registry = cls.app.extensions["registry"]
        cls.point = {"latitude": 7.068618391915484, "longitude": 126.28371843512271}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_fresh_database_imports_updated_data_and_serves_every_overlay(self):
        report = self.registry.release()
        self.assertEqual(report["package_id"], "Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02")
        self.assertEqual(len(report["hash_checks"]), 81)
        self.assertTrue(all(item["match"] for item in report["hash_checks"]))
        self.assertTrue(all(status == "validated" for status in report["layer_status"].values()))
        layers = self.client.get("/api/layers").get_json()
        self.assertEqual(len(layers["layers"]), 6)
        for layer in layers["layers"]:
            self.assertTrue(layer["available"])
            response = self.client.get(layer["image_url"])
            self.assertEqual(response.status_code, 200, layer["key"])
            self.assertEqual(response.mimetype, "image/png")
            self.assertTrue(response.data.startswith(b"\x89PNG"))
            response.close()
        self.assertEqual(self.client.get("/api/boundary").status_code, 200)
        for path in ("/", "/assess", "/criteria", "/help", "/admin/environment"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_updated_raw_cells_missing_data_and_pending_rules(self):
        profile = self.client.post("/api/environment", json=self.point).get_json()
        self.assertTrue(profile["complete"])
        for factor in profile["factors"]:
            entry = self.registry.layer(factor["key"])
            value, code, reason, cell = native_cell(entry["path"], self.point["longitude"], self.point["latitude"], entry["metadata"])
            self.assertEqual((factor["value"], factor["code"], factor["missing_reason"], factor["cell"]), (value, code, reason, cell))
            self.assertEqual(factor["version"], checksum(entry["path"]))
        self.assertAlmostEqual(next(f["value"] for f in profile["factors"] if f["key"] == "ph"), 5.0333333333, places=6)
        result = self.client.post("/api/assess", json={**self.point, "release_id": profile["versions"]["release"], "criteria_version": None}).get_json()
        self.assertEqual(result["configuration_state"], "model_configuration_pending")
        self.assertEqual(result["recommended_crop_ids"], [])
        self.assertFalse(result["results_simulated"])
        missing = self.client.post("/api/assess", json={"latitude": 7.005736322027118, "longitude": 126.33176730815134}).get_json()
        self.assertIn("ph", missing["missing_factors"])
        self.assertTrue(all(crop["criteria_status"] == "insufficient_data" for crop in missing["crops"]))
        with self.registry.connect() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM saved_assessments").fetchone()[0], 0)

    def test_overlapping_edge_cell_available_inside_but_outside_points_rejected(self):
        entry = self.registry.layer("rainfall")
        city = self.app.extensions["environment"].boundaries()["city_boundary"][0]["geometry"]
        with rasterio.open(entry["path"]) as ds:
            native = project_geometry(city, 4326, ds.crs)
            centres = geometry_mask([mapping(native)], out_shape=ds.shape, transform=ds.transform, invert=True)
            raw = ds.read(1, masked=True)
            candidates = np.argwhere(~np.ma.getmaskarray(raw) & ~centres)
            self.assertEqual(len(candidates), 73)
            row, column = candidates[0]
            x, y = ds.xy(int(row), int(column), offset="ul")
            inside_point = native.intersection(box(x, y-ds.res[1], x+ds.res[0], y)).representative_point()
            transform = Transformer.from_crs(ds.crs, 4326, always_xy=True)
            longitude, latitude = transform.transform(inside_point.x, inside_point.y)
            outside_longitude, outside_latitude = transform.transform(*ds.xy(int(row), int(column)))
        response = self.client.post("/api/environment", json={"latitude": latitude, "longitude": longitude})
        self.assertEqual(response.status_code, 200)
        rainfall = next(f for f in response.get_json()["factors"] if f["key"] == "rainfall")
        self.assertTrue(rainfall["available"])
        self.assertEqual(self.client.post("/api/environment", json={"latitude": outside_latitude, "longitude": outside_longitude}).status_code, 422)

    def test_restart_preserves_active_release_without_reimport(self):
        with patch("selecrop.import_environment", side_effect=AssertionError("Unexpected reimport")):
            second = create_app(self.config)
        self.assertEqual(second.extensions["registry"].active(), self.registry.active())
        self.assertEqual(second.test_client().post("/api/environment", json=self.point).status_code, 200)

    def test_corrupt_package_never_registers_or_activates(self):
        registry = Registry(Path(self.temp.name) / "rejected.sqlite3")
        original = checksum
        with patch("selecrop.data_import.environment_import.checksum", side_effect=lambda p: "changed" if str(p).endswith("Temperature_2001-2020_C_AllOverlap.tif") else original(p)):
            with self.assertRaisesRegex(ValueError, "checksum verification failed"):
                import_environment(registry, self.app.config["ENVIRONMENT_MANIFEST"], activate=True)
        self.assertIsNone(registry.active())
        with registry.connect() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM releases").fetchone()[0], 0)

    @unittest.skipUnless(Path("data/boundaries/Mati_Boundaries.gpkg").is_file()
                         and Path("data/rasters/Mati_Mean_Annual_Rainfall_2001-2020_mm.tif").is_file(),
                         "Optional historical kit is not part of the compact deployment checkout")
    def test_old_release_remains_pinnable_after_update(self):
        report = import_environment(self.registry, "data/layer_registry.json")
        active = self.registry.active()
        self.assertNotEqual(report["release"], active)
        response = self.client.post("/api/environment", json={**self.point, "release_id": report["release"]})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["versions"]["release"], report["release"])
        self.assertEqual(self.registry.active(), active)

    def test_real_http_server_starts_and_returns_updated_metadata(self):
        server = make_server("127.0.0.1", 0, self.app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/layers", timeout=10) as response:
                data = json.load(response)
            self.assertEqual(data["release_id"], self.registry.active())
            self.assertEqual(len(data["layers"]), 6)
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()
