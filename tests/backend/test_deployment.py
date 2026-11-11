import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
from scripts.check_deployment import verify_bundle, verify_index


class DeploymentBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = self.root / "layer_registry.json"
        self.manifest.write_text(json.dumps({"dataset_release": "engineering-deployment-fixture"}), encoding="utf-8")
        self.asset = self.root / "source.bin"
        self.asset.write_bytes(b"original engineering fixture")
        self.lines = [hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name
                      for path in (self.manifest, self.asset)]
        self.write_sums()

    def tearDown(self):
        self.temp.cleanup()

    def write_sums(self):
        (self.root / "SHA256SUMS.txt").write_text("\n".join(self.lines) + "\n", encoding="utf-8")

    def test_complete_bundle_keeps_all_listed_files_and_ignores_unlisted_archive(self):
        (self.root / "unused.zip").write_bytes(b"optional duplicate archive")
        files, report = verify_bundle(self.manifest)
        self.assertEqual(report["verified_checksums"], 2)
        self.assertEqual(report["required_files"], 3)
        self.assertNotIn(self.root / "unused.zip", files)
        self.assertEqual(report["package"], "engineering-deployment-fixture")

    def test_missing_asset_blocks_deployment(self):
        self.asset.unlink()
        with self.assertRaisesRegex(ValueError, "asset missing"):
            verify_bundle(self.manifest)

    def test_changed_asset_blocks_deployment(self):
        self.asset.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            verify_bundle(self.manifest)

    def test_unverified_manifest_and_escaping_paths_are_rejected(self):
        self.lines = [self.lines[1]]
        self.write_sums()
        with self.assertRaisesRegex(ValueError, "manifest is not covered"):
            verify_bundle(self.manifest)
        self.lines.append("0" * 64 + "  ../outside.bin")
        self.write_sums()
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            verify_bundle(self.manifest)

    def test_index_preflight_accepts_complete_staging_without_changing_it(self):
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True, capture_output=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True, capture_output=True)
        required, _ = verify_bundle(self.manifest)
        index = self.root / ".git/index"
        before = index.read_bytes()
        verify_index(self.root.resolve(), required)
        self.assertEqual(index.read_bytes(), before)

    def test_index_preflight_rejects_ignored_staged_files_without_unstaging_them(self):
        (self.root / ".gitignore").write_text("local-only.txt\n", encoding="utf-8")
        (self.root / "local-only.txt").write_text("not for deployment", encoding="utf-8")
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True, capture_output=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "add", "--force", "local-only.txt"], cwd=self.root, check=True, capture_output=True)
        required, _ = verify_bundle(self.manifest)
        index = self.root / ".git/index"
        before = index.read_bytes()
        with self.assertRaisesRegex(ValueError, "ignored files are still staged"):
            verify_index(self.root.resolve(), required)
        self.assertEqual(index.read_bytes(), before)
