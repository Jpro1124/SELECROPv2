import unittest
import json
from copy import deepcopy
from pathlib import Path
import tempfile
from unittest.mock import patch
from selecrop import create_app
from selecrop.services.mock_provider import MockProvider
from selecrop.models.mock import MockCropModels, MODEL_PATH
from selecrop.errors import AssessmentError


class PrototypeTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True, "ASSESSMENT_MODE": "prototype"}).test_client()
        self.point = {"latitude": 6.955, "longitude": 126.216}

    def post(self, **extras):
        return self.client.post("/api/assess", json={**self.point, **extras})

    def test_public_pages_and_original_logo(self):
        for path in ("/", "/assess", "/criteria", "/help", "/admin", "/api/criteria", "/api/sources"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        response = self.client.get("/brand/logo.png")
        self.assertEqual(response.mimetype, "image/png")
        self.assertTrue(response.data.startswith(b"\x89PNG"))
        response.close()

    def test_multiple_passing_crops_are_retained(self):
        data = self.post().get_json()
        self.assertEqual(data["recommended_crop_ids"], ["cacao", "robusta"])
        self.assertEqual(len(data["crops"]), 3)
        self.assertTrue(all(len(crop["comparisons"]) == 6 for crop in data["crops"]))
        self.assertEqual(data["location"]["city_validity"], "unverified")
        self.assertTrue(data["values_simulated"] and data["results_simulated"])
        self.assertIn("Prototype", data["warning"])

    def test_each_shared_missing_factor_makes_all_crops_insufficient(self):
        for key, *_ in MockProvider.FACTORS:
            with self.subTest(key=key):
                data = self.post(scenario="missing", missing_factor=key).get_json()
                self.assertEqual(data["missing_factors"], [key])
                self.assertFalse(data["complete"])
                self.assertFalse(data["recommended_crop_ids"])
                self.assertTrue(all(crop["criteria_status"] == "insufficient_data" for crop in data["crops"]))
                factor = next(f for f in data["factors"] if f["key"] == key)
                self.assertIsNone(factor["value"])
                self.assertTrue(factor["missing_reason"])

    def test_default_missing_scenario_uses_texture_and_retired_factor_is_rejected(self):
        self.assertEqual(self.post(scenario="missing").get_json()["missing_factors"], ["texture"])
        response = self.post(scenario="missing", missing_factor="drainage")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "invalid_factor")

    def test_zero_is_a_valid_value_and_no_crop_passes(self):
        data = self.post(scenario="none").get_json()
        rainfall = next(f for f in data["factors"] if f["key"] == "rainfall")
        self.assertEqual(rainfall["value"], 0)
        self.assertTrue(rainfall["available"])
        self.assertTrue(data["complete"])
        self.assertEqual(data["recommended_crop_ids"], [])
        self.assertTrue(all(crop["criteria_status"] == "fails_one_or_more" for crop in data["crops"]))
        self.assertTrue(all("rainfall" in crop["limiting_factors"] for crop in data["crops"]))

    def test_coordinates_reject_invalid_types_ranges_and_nonfinite_values(self):
        for value in (None, True, "6.955", [], {}, 91, -91, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertEqual(self.client.post("/api/assess", json={**self.point, "latitude": value}).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", json={**self.point, "longitude": 181}).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", json=[]).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", data="bad", content_type="application/json").status_code, 400)

    def test_coordinate_edges_and_zero_remain_valid_but_boundary_unverified(self):
        for latitude, longitude in ((0, 0), (90, 180), (-90, -180)):
            response = self.client.post("/api/assess", json={"latitude": latitude, "longitude": longitude})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json()["location"]["city_validity"], "unverified")

    def test_outside_service_and_release_errors_are_distinct(self):
        for extras, code, status in (({"scenario": "outside"}, "outside_city_demo", 422),
                                     ({"scenario": "error"}, "service_error", 503),
                                     ({"release_id": "obsolete"}, "refresh_required", 409),
                                     ({"scenario": "invalid"}, "invalid_scenario", 400)):
            with self.subTest(code=code):
                response = self.post(**extras)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.get_json()["error"], code)
                self.assertNotIn("crops", response.get_json())

    def test_reproducible_profile_and_assessment_under_pinned_release(self):
        environment = self.client.post("/api/environment", json=self.point).get_json()
        data = self.post(release_id=environment["versions"]["release"]).get_json()
        self.assertEqual(environment["factors"], data["factors"])
        self.assertEqual(environment["versions"], data["versions"])
        second = self.post().get_json()
        first = deepcopy(data)
        del first["request_id"], second["request_id"]
        self.assertEqual(first, second)

    def test_production_never_silently_falls_back_to_mock(self):
        client = create_app({"TESTING": True, "ASSESSMENT_MODE": "production"}).test_client()
        response = client.post("/api/assess", json=self.point)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json()["error"], "configuration_not_ready")
        self.assertNotIn("factors", response.get_json())

    def test_criteria_are_draft_and_mock_models_are_explicitly_simulated(self):
        data = self.client.get("/api/criteria").get_json()
        self.assertEqual(data["status"], "not_reviewed")
        self.assertTrue(all(crop["rules"] is None for crop in data["crops"]))
        result = self.post().get_json()
        self.assertEqual(result["recommendation"]["method"], "mock_model")
        for crop in result["crops"]:
            self.assertTrue(crop["model"]["available"])
            self.assertTrue(crop["model"]["simulated"])
            self.assertFalse(crop["model"]["trained"])
            self.assertEqual(crop["model"]["prediction"], crop["criteria_status"])
            self.assertEqual(crop["model"]["version"], result["versions"]["models"][crop["id"]])
        self.assertEqual(self.client.post("/admin").status_code, 405)

    def test_missing_shared_values_suppress_every_mock_prediction(self):
        for key, *_ in MockProvider.FACTORS:
            data = self.post(scenario="missing", missing_factor=key).get_json()
            self.assertTrue(all(crop["model"]["prediction"] is None for crop in data["crops"]))
            self.assertTrue(all(crop["model"]["simulated"] for crop in data["crops"]))

    def test_mock_model_version_is_pinned_and_changed_model_requires_refresh(self):
        profile = self.client.post("/api/environment", json=self.point).get_json()
        version = profile["versions"]["mock_model"]
        response = self.post(mock_model_version=version)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["versions"]["mock_model"], version)
        response = self.post(mock_model_version="outdated-mock")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.get_json()["error"], "refresh_required")

        # Content changes are rejected even if the declared version name is reused.
        with tempfile.TemporaryDirectory() as folder:
            spec = json.loads(MODEL_PATH.read_text())
            spec["crops"]["cacao"]["expected"][0] = 999
            path = Path(folder) / "changed.json"
            path.write_text(json.dumps(spec))
            with patch("selecrop.models.mock.MODEL_PATH", path):
                self.assertNotEqual(MockCropModels().version, version)
                response = self.post(mock_model_version=version)
                self.assertEqual(response.status_code, 409)

    def test_missing_mock_artifact_is_a_configuration_error_without_fallback(self):
        with tempfile.TemporaryDirectory() as folder, patch("selecrop.models.mock.MODEL_PATH", Path(folder) / "absent.json"):
            response = self.post()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json()["error"], "mock_model_unavailable")
        self.assertNotIn("crops", response.get_json())

    def test_model_checks_feature_schema_and_artifact_is_not_accepted_as_trained(self):
        model = MockCropModels()
        data = self.post().get_json()
        with self.assertRaisesRegex(AssessmentError, "features do not match"):
            model.predict("cacao", data["factors"][::-1])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"trained":true,"simulated":false}')
            with patch("selecrop.models.mock.MODEL_PATH", path):
                response = self.post()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json()["error"], "mock_model_unavailable")


if __name__ == "__main__":
    unittest.main()
