"""SQLite is the active registry. JSON manifests are imports, never runtime edits."""
import json
from pathlib import Path
import sqlite3
from contextlib import contextmanager
from ..errors import AssessmentError
from ..constants import FACTOR_KEYS

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS settings(name TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS releases(id TEXT PRIMARY KEY,status TEXT NOT NULL,metadata TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS layers(release_id TEXT REFERENCES releases(id),key TEXT,path TEXT NOT NULL,checksum TEXT NOT NULL,status TEXT NOT NULL,metadata TEXT NOT NULL,PRIMARY KEY(release_id,key));
CREATE TABLE IF NOT EXISTS criteria_versions(id TEXT PRIMARY KEY,status TEXT NOT NULL,metadata TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS crop_criteria(version TEXT REFERENCES criteria_versions(id),crop TEXT,factor TEXT,rule TEXT,citation TEXT,status TEXT NOT NULL DEFAULT 'draft',PRIMARY KEY(version,crop,factor));
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS saved_assessments(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),snapshot TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS models(id TEXT PRIMARY KEY,crop TEXT NOT NULL,metadata TEXT NOT NULL,status TEXT NOT NULL);
"""


class Registry:
    def __init__(self, database):
        self.path = Path(database)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def active(self):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE name='environment_release'").fetchone()
        return row[0] if row else None

    def release(self, release=None):
        if release is not None and (not isinstance(release, str) or not release or len(release) > 120):
            raise AssessmentError("invalid_release", "Select a registered release identifier.")
        release = release or self.active()
        with self.connect() as db:
            row = db.execute("SELECT * FROM releases WHERE id=?", (release,)).fetchone()
        if not row or row["status"] != "validated":
            raise AssessmentError("refresh_required" if release else "environment_unavailable", "Environmental release unavailable. Refresh or contact the project administrator.", 409 if release else 503)
        return {"id": row["id"], **json.loads(row["metadata"])}

    def layers(self, release=None):
        release = self.release(release)["id"]
        with self.connect() as db:
            rows = db.execute("SELECT * FROM layers WHERE release_id=? ORDER BY rowid", (release,)).fetchall()
        # Older immutable releases may contain additional source layers. Only
        # the current environmental factors and boundary are operational.
        return [{**dict(row), "metadata": json.loads(row["metadata"])} for row in rows
                if row["key"] in (*FACTOR_KEYS, "boundary")]

    def layer(self, key, release=None):
        for item in self.layers(release):
            if item["key"] == key:
                return item
        raise AssessmentError("unknown_layer", "Select a registered environmental layer.", 404)

    def activate(self, release):
        self.release(release)
        with self.connect() as db:
            db.execute("INSERT INTO settings VALUES('environment_release',?) ON CONFLICT(name) DO UPDATE SET value=excluded.value", (release,))

    def provisional_selection(self):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE name='provisional_model_bundle'").fetchone()
        return json.loads(row[0]) if row else None

    def criteria(self, version=None):
        if version is not None and (not isinstance(version, str) or not version or len(version) > 120):
            raise AssessmentError("invalid_criteria_version", "Select a registered criteria version.")
        with self.connect() as db:
            if not version:
                setting = db.execute("SELECT value FROM settings WHERE name='criteria_version'").fetchone()
                version = setting[0] if setting else None
            row = db.execute("SELECT * FROM criteria_versions WHERE id=?", (version,)).fetchone()
            if not row:
                if version:
                    raise AssessmentError("refresh_required", "Criteria version is no longer available. Reload the profile.", 409)
                return {"version": None, "status": "not_supplied", "rules": []}
            rules = db.execute("SELECT * FROM crop_criteria WHERE version=?", (version,)).fetchall()
        return {"version": version, "status": row["status"], "rules": [{**dict(rule), "rule": json.loads(rule["rule"]) if rule["rule"] else None} for rule in rules if rule["factor"] in FACTOR_KEYS]}
