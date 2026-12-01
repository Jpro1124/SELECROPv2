"""Regression coverage for management wiring and nested deployment packages."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from selecrop import create_app
from scripts.check_deployment import required_project_files


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.app = create_app({"TESTING": True, "AUTO_IMPORT": False,
                               "DATABASE": str(self.root / "registry.sqlite3"),
                               "DISPLAY_CACHE": str(self.root / "display")})
        self.runner = self.app.test_cli_runner()
        self.registry = self.app.extensions["registry"]
        self.input = self.root / "engineering-input.json"
        self.input.write_text("{}", encoding="utf-8")

    def test_environment_import_command_uses_this_app_registry_and_activation_option(self):
        with patch("selecrop.commands.import_environment", return_value={"release": "engineering"}) as importer:
            result = self.runner.invoke(args=["import-environment", str(self.input), "--activate"])
        self.assertEqual(result.exit_code, 0, result.output)
        importer.assert_called_once_with(self.registry, str(self.input), True)

    def test_criteria_import_command_uses_this_app_registry(self):
        with patch("selecrop.data_import.criteria_import.import_criteria", return_value="draft only") as importer:
            result = self.runner.invoke(args=["import-draft-criteria", str(self.input)])
        self.assertEqual(result.exit_code, 0, result.output)
        importer.assert_called_once_with(self.registry, str(self.input), False)

    def test_activation_command_uses_registry(self):
        with patch.object(self.registry, "activate") as activate:
            result = self.runner.invoke(args=["activate-environment", "engineering-release"])
        self.assertEqual(result.exit_code, 0, result.output)
        activate.assert_called_once_with("engineering-release")

    def test_build_command_uses_pinned_release_and_display_service(self):
        displays = self.app.extensions["displays"]
        with patch.object(displays, "layers", return_value={"layers": [{"key": "slope", "available": True}]}), \
             patch.object(displays, "generate", return_value=(None, {"width": 2, "height": 3}, "engineering-hash")) as generate:
            result = self.runner.invoke(args=["build-displays", "--release-id", "engineering-release"])
        self.assertEqual(result.exit_code, 0, result.output)
        generate.assert_called_once_with("slope", "engineering-release")
        self.assertIn("EPSG:3857", result.output)

    def test_deployment_inventory_includes_nested_runtime_modules(self):
        nested = self.root / "selecrop/services/environment_service.py"
        nested.parent.mkdir(parents=True)
        nested.write_text("# engineering fixture\n", encoding="utf-8")
        self.assertIn(nested, required_project_files(self.root))
        self.assertIn(self.root / "models/mock/crop_models.json", required_project_files(self.root))
