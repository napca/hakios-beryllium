"""Offline coverage of the relationship between the export and its lock file."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
check = runpy.run_path(str(ROOT / "tools/tests/check-docs.py"))["check"]


class ExportComponents(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "sources.json").write_bytes((ROOT / "sources.json").read_bytes())
        self.lock = {"kernel": {"revision": "a" * 40}, "opencore": {"revision": "b" * 40}}
        self.components = {}
        for name, pin in self.lock.items():
            patch = self.root / (name + ".patch")
            patch.write_text(name)
            self.components[name] = {
                "baseline": pin["revision"], "patch": patch.name,
                "patch_sha256": hashlib.sha256(patch.read_bytes()).hexdigest(), "files": [],
            }

    def errors(self):
        (self.root / "upstream.lock.json").write_text(json.dumps({"components": self.lock}))
        (self.root / "source-manifest.json").write_text(json.dumps({
            "components": self.components, "artifacts": [],
        }))
        return check(self.root)[1]

    def test_matching_components(self):
        self.assertEqual(self.errors(), [])

    def test_missing_export(self):
        del self.components["opencore"]
        self.assertEqual(self.errors(), ["source export: missing from source-manifest.json: opencore"])

    def test_unpinned_export(self):
        del self.lock["kernel"]
        self.assertEqual(self.errors(), ["source export: missing from upstream.lock.json: kernel"])

    def test_empty_export(self):
        self.components.clear()
        self.assertEqual(self.errors(), ["source export: missing from source-manifest.json: kernel, opencore"])

    def test_both_empty(self):
        self.components.clear()
        self.lock.clear()
        self.assertEqual(self.errors(), ["source export: no components"])

    def test_revision_still_checked(self):
        self.components["kernel"]["baseline"] = "c" * 40
        self.assertEqual(self.errors(), ["source export: baseline/lock mismatch"])

    def test_malformed_component_tables(self):
        self.components = []
        self.assertEqual(self.errors(), ["source export: components must be objects"])


if __name__ == "__main__":
    unittest.main()
