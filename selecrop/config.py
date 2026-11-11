"""Defaults resolved from the project root, independent of working directory."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ENVIRONMENT_MANIFEST = PROJECT_ROOT / "data/releases/Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02/layer_registry.json"


def default_config():
    return {
        "ASSESSMENT_MODE": os.getenv("ASSESSMENT_MODE", "draft"),
        "ENABLE_USER_ACCOUNTS": False,
        "MAX_CONTENT_LENGTH": 16384,
        "DATABASE": str(PROJECT_ROOT / "instance/selecrop.sqlite3"),
        "ENVIRONMENT_MANIFEST": str(DEFAULT_ENVIRONMENT_MANIFEST),
        "AUTO_IMPORT": True,
        "DISPLAY_CACHE": str(PROJECT_ROOT / "instance/display"),
        "PHOTON_ENDPOINT": os.getenv("PHOTON_ENDPOINT", "https://photon.komoot.io/api/"),
    }
