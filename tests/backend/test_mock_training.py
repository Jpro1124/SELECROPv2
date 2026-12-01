"""Synthetic-only model training/inference evidence; no agricultural validity."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from selecrop import create_app
from selecrop.config import PROJECT_ROOT
from selecrop.constants import CROPS, FACTOR_KEYS
from selecrop.errors import AssessmentError
from selecrop.gis import checksum
from selecrop.models.mock import MockCropModels
from selecrop.services.mock_provider import MockProvider


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "Optional research dependencies required")
class MockTrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scripts.train_mock_models import train_demo, GENERATED_ROOT
        GENERATED_ROOT.mkdir(parents=True, exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(dir=GENERATED_ROOT)
        cls.root = Path(cls.temp.name)
        cls.output = cls.root / "engineering-fixture"
        cls.bundle = train_demo(cls.output, 240, 42)
        cls.config = {"TESTING": True, "AUTO_IMPORT": False, "ASSESSMENT_MODE": "prototype",
                      "DATABASE": str(cls.root / "app.sqlite3"), "MOCK_TRAINED_BUNDLE": str(cls.output)}
        cls.client = create_app(cls.config).test_client()
        cls.point = {"latitude": 6.955, "longitude": 126.216}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_generator_is_reproducible_synthetic_only_and_does_not_use_guest_coordinates(self):
        from scripts.train_mock_models import synthetic_rows
        spec = MockCropModels().spec
        rows = synthetic_rows(240, 42, spec)
        self.assertEqual(rows, synthetic_rows(240, 42, spec))
        self.assertNotEqual(rows, synthetic_rows(240, 43, spec))
        self.assertTrue(all("latitude" not in row and "longitude" not in row for row in rows))
        self.assertEqual({row["split"] for row in rows}, {"train", "validation", "test"})
        self.assertTrue(all(all(type(row[key]) is float for key in FACTOR_KEYS[:-1]) for row in rows))

    def test_nine_fitted_candidates_export_three_selected_pipelines_and_actual_metrics(self):
        import joblib
        import numpy as np
        self.assertEqual(len(list((self.output / "candidates").glob("*.joblib"))), 9)
        self.assertEqual(len(list(self.output.glob("*.joblib"))), 3)
        report = json.loads((self.output / "evaluation.json").read_text())
        rows = [json.loads(line) for line in (self.output / "synthetic_data.jsonl").read_text().splitlines()]
        expected_mean = np.mean([row["rainfall"] for row in rows if row["split"] == "train"])
        for crop, _, _ in CROPS:
            selected = joblib.load(self.output / f"{crop}.joblib")
            self.assertAlmostEqual(selected.named_steps["preprocessing"].named_transformers_["numeric"].mean_[0], expected_mean)
            for candidate in report["crops"][crop]["candidates"].values():
                self.assertEqual(np.array(candidate["test"]["confusion_matrix"]).sum(), 48)
                self.assertTrue(0 <= candidate["validation"]["balanced_accuracy"] <= 1)
        self.assertEqual(report["scope"], "synthetic_demo_only")
        self.assertFalse(self.bundle["production_activation"])

    def test_configured_app_uses_saved_classifiers_with_explicit_synthetic_metadata(self):
        profile = self.client.post("/api/environment", json=self.point).get_json()
        response = self.client.post("/api/assess", json={**self.point, "mock_model_version": profile["versions"]["mock_model"],
                                                       "criteria_version": profile["versions"]["criteria"]})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["values_simulated"] and data["results_simulated"])
        self.assertIn("synthetic", data["warning"])
        for crop in data["crops"]:
            self.assertTrue(crop["model"]["trained"] and crop["model"]["simulated"])
            self.assertEqual(crop["model"]["training_scope"], "synthetic_demo_only")
            self.assertFalse(crop["model"]["agriculturally_validated"])
            self.assertIn(crop["model"]["prediction"], ("meets_all", "fails_one_or_more"))
        stale = self.client.post("/api/assess", json={**self.point, "mock_model_version": "old"})
        self.assertEqual(stale.status_code, 409)

    def test_draft_app_mock_profile_roundtrip_does_not_lookup_fictional_criteria_in_registry(self):
        from unittest.mock import Mock
        app = create_app({**self.config, "ASSESSMENT_MODE": "draft"})
        registry, environment = Mock(), Mock()
        registry.release.return_value = {"id": "engineering-environment"}
        registry.criteria.side_effect = AssertionError("Mock criteria must not enter the real registry")
        environment.location.return_value = {**self.point, "city_validity": "inside"}
        service = app.extensions["recommendations"]
        service.registry, service.environment = registry, environment
        client = app.test_client()
        payload = {**self.point, "provider": "mock", "release_id": "engineering-environment"}
        profile_response = client.post("/api/environment", json=payload)
        self.assertEqual(profile_response.status_code, 200)
        profile = profile_response.get_json()
        result = client.post("/api/assess", json={**payload,
            "criteria_version": profile["versions"]["criteria"], "mock_model_version": profile["versions"]["mock_model"]})
        self.assertEqual(result.status_code, 200)
        self.assertTrue(all(crop["model"]["trained"] and crop["model"]["simulated"] for crop in result.get_json()["crops"]))
        registry.criteria.assert_not_called()

    def test_missing_factors_never_call_predict_or_impute(self):
        from selecrop.models.trained_mock import TrainedMockCropModels
        model = TrainedMockCropModels(self.output)
        factors = MockProvider().assess({**self.point, "scenario": "missing"})["factors"]
        for crop, _, _ in CROPS:
            with patch.object(model.pipelines[crop], "predict", side_effect=AssertionError("Missing input must not reach classifier")):
                status, _, metadata = model.predict(crop, factors)
            self.assertEqual(status, "insufficient_data")
            self.assertIsNone(metadata["prediction"])

    def test_artifact_tampering_fails_explicitly_before_deserialization(self):
        from selecrop.models.trained_mock import TrainedMockCropModels
        path = self.output / "cacao.joblib"
        raw = path.read_bytes()
        try:
            path.write_bytes(raw + b"changed")
            with self.assertRaises(AssessmentError) as error:
                TrainedMockCropModels(self.output)
            self.assertEqual(error.exception.code, "mock_model_unavailable")
        finally:
            path.write_bytes(raw)
        manifest_path = self.output / "bundle.json"
        raw = manifest_path.read_bytes()
        try:
            invalid = json.loads(raw)
            invalid["version"] = None
            manifest_path.write_text(json.dumps(invalid))
            with self.assertRaises(AssessmentError):
                TrainedMockCropModels(self.output)
        finally:
            manifest_path.write_bytes(raw)

    def test_real_provider_and_production_never_load_demo_classifiers(self):
        from selecrop.services.recommendation_service import PracticeAssessment
        from unittest.mock import Mock
        factors = MockProvider().assess(self.point)["factors"]
        for factor in factors:
            factor["code"] = None
        registry, environment = Mock(), Mock()
        registry.release.return_value = {"id": "engineering"}
        registry.provisional_selection.return_value = None
        registry.criteria.return_value = {"version": None}
        registry.layers.return_value = []
        environment.extract.return_value = ({**self.point, "city_validity": "inside"}, factors)
        service = PracticeAssessment(registry, environment, "invalid/demo/path")
        with patch("selecrop.models.trained_mock.TrainedMockCropModels", side_effect=AssertionError("Real path must not load demos")):
            data = service.response({**self.point, "provider": "draft"}, assess=True)
        self.assertEqual(data["configuration_state"], "model_configuration_pending")
        client = create_app({**self.config, "ASSESSMENT_MODE": "production"}).test_client()
        self.assertEqual(client.post("/api/assess", json=self.point).get_json()["error"], "configuration_not_ready")

    def test_training_does_not_overwrite_and_loader_rejects_external_path(self):
        from scripts.train_mock_models import train_demo
        from selecrop.models.trained_mock import TrainedMockCropModels
        before = checksum(self.output / "bundle.json")
        with self.assertRaisesRegex(ValueError, "already exists"):
            train_demo(self.output, 240, 42)
        self.assertEqual(before, checksum(self.output / "bundle.json"))
        with self.assertRaises(AssessmentError):
            TrainedMockCropModels(PROJECT_ROOT / "models/trained")


if __name__ == "__main__":
    unittest.main()
