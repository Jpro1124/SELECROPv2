"""Trusted local Flask commands; no public mutation endpoints."""
import sys
import click
from flask import current_app
from .data_import.environment_import import import_environment


def register_commands(app):
    @app.cli.command("activate-provisional-models")
    @click.argument("directory", type=click.Path(exists=True, file_okay=False))
    def provisional_command(directory):
        import json
        from datetime import datetime, timezone
        from pathlib import Path
        from .config import PROJECT_ROOT
        from .models.provisional import ProvisionalModels
        from .gis import checksum
        registry = current_app.extensions["registry"]
        root = Path(directory).resolve()
        model = ProvisionalModels(registry, registry.active(), root)
        backup_root = PROJECT_ROOT / "instance/backups"
        backup_root.mkdir(parents=True, exist_ok=True)
        backup = backup_root / ("before-provisional-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".sqlite3")
        import sqlite3
        from contextlib import closing
        with registry.connect() as source, closing(sqlite3.connect(backup)) as target:
            source.backup(target)
        selection = {"path": str(root), "sha256": checksum(root / "bundle.json"), "id": model.version, "status": "provisional"}
        with registry.connect() as db:
            db.execute("INSERT INTO settings VALUES('provisional_model_bundle',?) ON CONFLICT(name) DO UPDATE SET value=excluded.value", (json.dumps(selection),))
        click.echo(f"Selected unvalidated provisional rules/models locally: {model.version}. Production remains blocked. Backup: {backup}")

    @app.cli.command("import-environment")
    @click.argument("manifest", type=click.Path(exists=True))
    @click.option("--activate", is_flag=True)
    def import_command(manifest, activate):
        import json
        click.echo(json.dumps(import_environment(current_app.extensions["registry"], manifest, activate), indent=2))

    @app.cli.command("activate-environment")
    @click.argument("release")
    def activate_command(release):
        current_app.extensions["registry"].activate(release)
        click.echo(f"Active environmental release: {release}")

    @app.cli.command("build-displays")
    @click.option("--release-id", default=None)
    def build_command(release_id):
        displays = current_app.extensions["displays"]

        for layer in displays.layers(release_id)["layers"]:
            if layer["available"]:
                _, spec, digest = displays.generate(
                    layer["key"], release_id
                )
                click.echo(
                    f"{layer['key']}: "
                    f"{spec['width']} x {spec['height']} "
                    f"EPSG:3857 SHA256 {digest}",
                    file=sys.stdout,
                )

    @app.cli.command("import-draft-criteria")
    @click.argument("filename", type=click.Path(exists=True))
    @click.option("--activate", is_flag=True)
    def criteria_command(filename, activate):
        from .data_import.criteria_import import import_criteria
        click.echo(import_criteria(current_app.extensions["registry"], filename, activate))
