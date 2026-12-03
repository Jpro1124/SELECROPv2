"""Provisional rule, spatial exclusion and inference regression checks."""
from copy import deepcopy
import json
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np

from selecrop import create_app
from selecrop.config import PROJECT_ROOT
from selecrop.constants import CROPS, FACTOR_KEYS
from selecrop.errors import AssessmentError
from selecrop.models.provisional import ProvisionalModels
from selecrop.models.provisional_rules import adopt_draft, label, compare
from research.pipeline.spatial import separate, shared_cells
from research.pipeline.train import train

DRAFT = PROJECT_ROOT / "data/crop_requirements/draft/manuscript_2026-12-01.json"


class ProvisionalTests(unittest.TestCase):
    def test_criteria_page_lists_all_three_crops_with_or_without_provisional_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            app = create_app({"TESTING": True, "ASSESSMENT_MODE": "draft", "AUTO_IMPORT": False,
                              "DATABASE": str(Path(directory) / "criteria.sqlite3")})
            client = app.test_client()
            provider = app.extensions["recommendations"]
            provisional = adopt_draft(DRAFT)
            provisional["crops"]["cacao"]["rainfall"]["rule"]["maximum"] = 2100
            for bundle, cacao_rainfall in ((None, "1,500–2,000"), (Mock(criteria=provisional), "1,500–2,100")):
                with self.subTest(bundle_selected=bundle is not None), patch.object(provider, "provisional_models", return_value=bundle):
                    page = client.get("/criteria")
                    self.assertEqual(page.status_code, 200)
                    html = page.get_data(as_text=True)
                    self.assertIn("Draft · Awaiting agricultural review", html)
                    self.assertIn("User-supplied documented requirements", html)
                    for crop, expected in (
                        ("cacao", (cacao_rainfall, "23–25", "300–1,200", "≥ 0 and &lt; 8", "5.0–6.5", "Heavy clay")),
                        ("robusta", ("1,500–3,000", "≤ 20.5", "600–1,200", "≥ 0 and &lt; 8", "5.0–6.5", "Heavy clay")),
                        ("ube", ("1,200–4,000", "25–30", "0–900", "0–15", "4.8–6.5", "Sandy loam, Silt loam, Clay loam")),
                    ):
                        section = html.split(f'<section id="{crop}"', 1)[1].split("</section>", 1)[0]
                        self.assertEqual(section.count('<th scope="row">'), 6)
                        for value in expected:
                            self.assertIn(value, section)

    def test_requirements_are_preserved_without_invented_review_or_texture_crosswalk(self):
        source = DRAFT.read_bytes()
        criteria = adopt_draft(DRAFT)
        self.assertEqual(criteria["status"], "provisional")
        self.assertFalse(criteria["expert_reviewed"])
        self.assertIsNone(criteria["review"]["reviewer"])
        self.assertEqual(set(criteria["crops"]["cacao"]), set(FACTOR_KEYS))
        self.assertEqual(criteria["crops"]["robusta"]["temperature"]["rule"]["maximum"], 20.5)
        slope = criteria["crops"]["cacao"]["slope"]["rule"]
        self.assertEqual(compare(0, None, slope), "pass")
        self.assertEqual(compare(8, None, slope), "fail")
        texture = criteria["crops"]["cacao"]["texture"]["rule"]
        self.assertEqual(compare("Clay", None, texture), "pass")
        self.assertEqual(compare("Loam", None, texture), "fail")
        self.assertEqual(DRAFT.read_bytes(), source)

    def test_missing_shared_data_overrides_other_rule_failures(self):
        criteria = adopt_draft(DRAFT)
        row = dict(rainfall=0, temperature=26, elevation=0, slope=0, ph=None, texture="Clay loam", ph_missing_reason="source_nodata")
        self.assertTrue(all(label(row, criteria, crop)[0] == "insufficient_data" for crop, _, _ in CROPS))

    def test_geographic_buffers_and_source_cell_purge_do_not_use_labels(self):
        rows = []
        for index, split in enumerate(("train", "train", "validation", "validation", "test", "test")):
            row = {"point_id": str(index), "block_id": f"{index}:0", "split": split,
                   "easting": index * 5000 + 2500, "northing": 2500}
            for key in FACTOR_KEYS:
                row[key], row[key + "_cell"] = 0, {"row": 0, "column": index}
            rows.append(row)
        rows[0]["rainfall_cell"] = rows[2]["rainfall_cell"]
        rows[1]["easting"] = 9900
        report = separate(rows, 5000, 1000)
        self.assertFalse(rows[0]["spatial_eligible"])
        self.assertIn("shared_native_cell", rows[0]["spatial_exclusion_reason"])
        self.assertFalse(rows[1]["spatial_eligible"])
        self.assertEqual(rows[1]["spatial_exclusion_reason"], "geographic_buffer")
        self.assertTrue(rows[2]["spatial_eligible"])
        self.assertTrue(all(value == 0 for value in shared_cells(rows).values()))
        self.assertEqual(report["buffer_metres_per_side"], 1000)

    @unittest.skipUnless(importlib.util.find_spec("sklearn"), "Optional research dependencies required")
    def test_partial_comparison_fits_viable_crop_without_faking_other_models(self):
        rows = []
        criteria = adopt_draft(DRAFT)
        for split in ("train", "validation", "test"):
            for i in range(20):
                row = dict(point_id=f"{split}:{i}", block_id=split, split=split, spatial_eligible=True,
                           rainfall=1800, temperature=26, elevation=100, slope=float(i), ph=5.5, texture="Clay loam")
                for crop, _, _ in CROPS:
                    row[crop + "_label"] = label(row, criteria, crop)[0]
                rows.append(row)
        with tempfile.TemporaryDirectory() as directory:
            report = train(rows, criteria, Path(directory), allow_partial=True)
            self.assertEqual(report["crops"]["cacao"]["status"], "not_evaluable")
            self.assertIsNone(report["crops"]["robusta"]["selected"])
            self.assertIsNone(report["crops"]["robusta"]["candidates"]["svm"]["test"])
            self.assertEqual(report["crops"]["ube"]["status"], "evaluated")
            self.assertEqual(len(list(Path(directory).glob("*.joblib"))), 4)

    def model_fixture(self):
        model = ProvisionalModels.__new__(ProvisionalModels)
        model.criteria = adopt_draft(DRAFT)
        model.version = "engineering-provisional-only"
        pipeline = Mock()
        pipeline.predict.return_value = np.array([1])
        pipeline.classes_ = np.array([0, 1])
        pipeline.predict_proba.return_value = np.array([[.17, .83]])
        model.pipelines = {"ube": pipeline}
        model.spec = {"selected": {crop: {"status": "evaluated" if crop == "ube" else "not_evaluable",
                                         "algorithm": "random_forest" if crop == "ube" else None,
                                         "reason": None if crop == "ube" else "Engineering one-class fixture"} for crop, _, _ in CROPS}}
        values = dict(rainfall=1800, temperature=26, elevation=100, slope=0, ph=5.5, texture="Clay loam")
        data = {"factors": [{"key": key, "value": value, "label": key, "code": None, "unit": "fixture",
                            "missing_reason": None, "source": "Engineering fixture"} for key, value in values.items()],
                "versions": {"release": "engineering"}, "crops": [], "recommended_crop_ids": []}
        return model, data

    def test_inference_shows_rule_and_model_results_separately_and_pins_versions(self):
        model, data = self.model_fixture()
        result = model.assess(data, {"criteria_version": model.criteria["version"], "model_bundle_version": model.version}, True)
        self.assertFalse(result["values_simulated"] or result["results_simulated"])
        self.assertTrue(result["provisional"])
        self.assertEqual(result["recommended_crop_ids"], ["ube"])
        self.assertFalse(result["crops"][0]["model"]["available"])
        self.assertEqual(result["crops"][2]["model"]["prediction"], "meets_all")
        self.assertEqual(result["crops"][2]["model"]["probabilities"]["meets_all"], .83)
        self.assertEqual(result["crops"][2]["model"]["predicted_class_probability"], .83)
        self.assertFalse(result["crops"][2]["model"]["probability_calibrated"])
        self.assertIsNone(result["crops"][0]["model"]["probabilities"])
        for payload in ({"criteria_version": None}, {"model_bundle_version": "old"}):
            with self.assertRaises(AssessmentError) as error:
                model.assess(deepcopy(data), payload, False)
            self.assertEqual(error.exception.code, "refresh_required")

    def test_missing_factors_skip_estimator_calls_and_rules_guard_disagreeing_model(self):
        model, data = self.model_fixture()
        data["factors"][0].update(value=None, missing_reason="source_nodata")
        result = model.assess(data, {}, True)
        model.pipelines["ube"].predict.assert_not_called()
        model.pipelines["ube"].predict_proba.assert_not_called()
        self.assertTrue(all(crop["model"]["probabilities"] is None for crop in result["crops"]))
        self.assertTrue(all(crop["criteria_status"] == "insufficient_data" for crop in result["crops"]))
        model, data = self.model_fixture()
        data["factors"][0]["value"] = 0
        result = model.assess(data, {}, True)
        self.assertEqual(result["recommended_crop_ids"], [])
        self.assertEqual(result["crops"][2]["criteria_status"], "fails_one_or_more")
        self.assertEqual(result["crops"][2]["model"]["prediction"], "meets_all")
        self.assertFalse(result["crops"][2]["model"]["agreement_with_rules"])

    def test_probability_uses_class_order_and_rejects_invalid_estimates(self):
        model, data = self.model_fixture()
        model.pipelines["ube"].classes_ = np.array([1, 0])
        model.pipelines["ube"].predict_proba.return_value = np.array([[.83, .17]])
        self.assertEqual(model.assess(data, {}, True)["crops"][2]["model"]["probabilities"]["meets_all"], .83)
        for estimates in (np.array([[float("nan"), 1]]), np.array([[.8, .8]]), np.array([[-.1, 1.1]])):
            model, data = self.model_fixture()
            model.pipelines["ube"].predict_proba.return_value = estimates
            with self.assertRaises(AssessmentError) as error:
                model.assess(data, {}, True)
            self.assertEqual(error.exception.code, "provisional_inference_error")

    def test_loader_rejects_external_or_missing_bundles_as_configuration_errors(self):
        with self.assertRaises(AssessmentError) as error:
            ProvisionalModels(Mock(), "engineering", PROJECT_ROOT / "models/mock")
        self.assertEqual(error.exception.code, "provisional_configuration_error")

    @unittest.skipUnless(importlib.util.find_spec("sklearn"), "Optional research dependencies required")
    def test_probability_matches_the_actual_random_forest_mean_tree_estimate(self):
        from sklearn.compose import ColumnTransformer
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
        from sklearn.pipeline import Pipeline
        from sklearn.ensemble import RandomForestClassifier
        features = np.array([[1000 + i * 200, 26, 100, i, 5.5, "Clay loam"] for i in range(10)], dtype=object)
        fitted = Pipeline([("preprocessing", ColumnTransformer([("numeric", StandardScaler(), list(range(5))),
                             ("texture", OneHotEncoder(sparse_output=False), [5])])),
                           ("classifier", RandomForestClassifier(n_estimators=5, max_depth=1, random_state=42))])
        fitted.fit(features, [0] * 5 + [1] * 5)
        model, data = self.model_fixture()
        model.pipelines["ube"] = fitted
        inputs = np.array([[item["value"] for item in data["factors"]]], dtype=object)
        transformed = fitted.named_steps["preprocessing"].transform(inputs)
        manual = np.mean([tree.predict_proba(transformed) for tree in fitted.named_steps["classifier"].estimators_], axis=0)[0]
        returned = model.assess(data, {}, True)["crops"][2]["model"]["probabilities"]
        self.assertAlmostEqual(returned["meets_all"], manual[1])
        self.assertAlmostEqual(returned["fails_one_or_more"], manual[0])


if __name__ == "__main__":
    unittest.main()
