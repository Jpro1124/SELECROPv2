"""Verified report downloads and metric calculations; engineering fixtures only."""
import json
import importlib.util
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
import zipfile

from selecrop import create_app
from selecrop.gis import checksum
from selecrop.services.model_report_service import load_report, report_file
from selecrop.errors import AssessmentError
from scripts.generate_model_reports import render_reports, verify_metrics


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Optional report plotting dependencies required")
class ModelReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.version = "engineering-report-fixture"
        cls.directory = cls.root / cls.version
        perfect = {"accuracy": 1.0, "balanced_accuracy": 1.0, "precision": 1.0, "recall": 1.0, "f1": 1.0,
                   "confusion_matrix": [[10, 0], [0, 5]]}
        cls.evaluation = {"crops": {crop: {"status": "not_evaluable", "selected": None, "reason": "Engineering one-class fixture",
            "candidates": {name: {"validation": None, "test": None} for name in ("random_forest", "svm", "gradient_boosting")}} for crop in ("cacao", "robusta")}}
        cls.evaluation["crops"]["ube"] = {"status": "evaluated", "selected": "random_forest", "candidates": {
            name: {"validation": perfect, "test": perfect} for name in ("random_forest", "svm", "gradient_boosting")}}
        cls.counts = {crop: {split: {"meets_all": 5 if crop == "ube" else 0, "fails_one_or_more": 10, "insufficient_data": 0}
                            for split in ("train", "validation", "test")} for crop in ("cacao", "robusta", "ube")}
        # The same canonical serialization used by real report snapshots.
        from research.pipeline.data import write_json
        snapshot = cls.root / "source-evaluation.json"
        write_json(snapshot, cls.evaluation)
        evaluation_digest = checksum(snapshot)
        render_reports(cls.evaluation, cls.counts, {}, cls.directory, cls.version, "engineering-bundle-digest", "engineering-analysis-digest", evaluation_digest)
        cls.model = SimpleNamespace(version=cls.version, digest="engineering-bundle-digest", spec={"artifacts": {"evaluation.json": evaluation_digest}})
        cls.app = create_app({"TESTING": True, "AUTO_IMPORT": False, "ASSESSMENT_MODE": "draft",
                              "DATABASE": str(cls.root / "app.sqlite3"), "MODEL_REPORT_ROOT": str(cls.root)})
        cls.app.extensions["recommendations"].provisional_models = lambda: cls.model
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_report_page_contains_metric_names_figures_and_actual_na_states(self):
        response = self.client.get("/model-evaluation")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        for label in ("Balanced accuracy", "Precision", "Recall", "F1-score", "100.00%", "N/A", "not evaluable", "uncalibrated", "model_evaluation.zip"):
            self.assertIn(label, text)
        self.assertIn("ube_random_forest_confusion.png", text)
        self.assertIn("cacao_not_evaluable.png", text)

    def test_report_images_csv_and_zip_are_downloadable_and_hash_verified(self):
        _, manifest, data = load_report(self.model, self.root)
        self.assertEqual(len(data["figures"]["ube"]), 8)
        for name in ("ube_accuracy.png", "ube_balanced_accuracy.png", "ube_precision.png", "ube_recall.png", "ube_f1.png", "ube_svm_confusion.png", "model_comparison.csv", "model_evaluation.zip"):
            response = self.client.get("/model-evaluation/files/" + name + "?bundle=" + self.version + "&download=1")
            self.assertEqual(response.status_code, 200, name)
            self.assertIn("attachment", response.headers["Content-Disposition"])
            self.assertEqual(checksum(report_file(self.directory, manifest, name)), manifest["files"][name])
            response.close()
        with zipfile.ZipFile(self.directory / "model_evaluation.zip") as archive:
            self.assertIn("report.html", archive.namelist())
            self.assertIn("ube_f1.png", archive.namelist())

    def test_unknown_stale_and_tampered_report_files_fail_explicitly(self):
        self.assertEqual(self.client.get("/model-evaluation?bundle=old").status_code, 409)
        self.assertEqual(self.client.get("/model-evaluation/files/unlisted.txt").status_code, 404)
        path = self.directory / "ube_accuracy.png"
        raw = path.read_bytes()
        try:
            path.write_bytes(raw + b"changed")
            self.assertEqual(self.client.get("/model-evaluation/files/ube_accuracy.png").status_code, 503)
        finally:
            path.write_bytes(raw)
        _, manifest, _ = load_report(self.model, self.root)
        with self.assertRaises(AssessmentError):
            report_file(self.directory, manifest, "../source-evaluation.json")

    def test_confusion_counts_must_match_the_reported_metrics(self):
        metrics = dict(self.evaluation["crops"]["ube"]["candidates"]["svm"]["test"])
        verify_metrics(metrics)
        metrics["accuracy"] = .5
        with self.assertRaisesRegex(ValueError, "disagree"):
            verify_metrics(metrics)

    def test_absent_selection_has_a_clear_empty_report_page(self):
        original = self.app.extensions["recommendations"].provisional_models
        try:
            self.app.extensions["recommendations"].provisional_models = lambda: None
            self.assertIn("No provisional model evaluation", self.client.get("/model-evaluation").get_data(as_text=True))
            self.assertEqual(self.client.get("/model-evaluation/files/model_evaluation.zip").status_code, 404)
        finally:
            self.app.extensions["recommendations"].provisional_models = original


if __name__ == "__main__":
    unittest.main()
