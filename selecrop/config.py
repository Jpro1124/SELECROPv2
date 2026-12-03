"""Defaults resolved from the project root, independent of working directory."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ENVIRONMENT_MANIFEST = PROJECT_ROOT / "data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/layer_registry.json"
RENDER_PROVISIONAL_BUNDLE = (
    "models/provisional/mati-render-v1",
    "3c63f7cb97fc955d2d7eb701c68e99fcc30e8545142c2b87e4a94e45757b050b",
)


def default_config():
    return {
        "ASSESSMENT_MODE": os.getenv("ASSESSMENT_MODE", "draft"),
        "MOCK_TRAINED_BUNDLE": os.getenv("MOCK_TRAINED_BUNDLE") or None,
        "PROVISIONAL_DEPLOYMENT_BUNDLE": RENDER_PROVISIONAL_BUNDLE if os.getenv("RENDER") == "true" else None,
        "MODEL_REPORT_ROOT": str(PROJECT_ROOT / "reports/model-evaluation"),
        "ENABLE_USER_ACCOUNTS": False,
        "MAX_CONTENT_LENGTH": 16384,
        "DATABASE": str(PROJECT_ROOT / "instance/selecrop.sqlite3"),
        "ENVIRONMENT_MANIFEST": str(DEFAULT_ENVIRONMENT_MANIFEST),
        "AUTO_IMPORT": True,
        "DISPLAY_CACHE": str(PROJECT_ROOT / "instance/display"),
        "PHOTON_ENDPOINT": os.getenv("PHOTON_ENDPOINT", "https://photon.komoot.io/api/"),
    }
