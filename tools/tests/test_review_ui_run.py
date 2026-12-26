#!/usr/bin/env python3
"""Offline run-state and evidence-regression tests with synthetic temporary files."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("review_ui_run", Path(__file__).with_name("review-ui-run.py"))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RunReview(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = {}
        for name, key in (("boot.img", "boot_sha256"), ("kernel", "kernel_sha256")):
            data = ("synthetic " + name).encode()
            (self.root / name).write_bytes(data)
            self.manifest[key] = hashlib.sha256(data).hexdigest()
        self.write("run-manifest.json", self.manifest)

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value) + "\n")

    def test_unused_is_not_authorized_and_review_is_read_only(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        report = MODULE.review(self.root)
        self.assertFalse(report["never_reuse"])
        self.assertIn("not assessed", report["launch_readiness"])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_each_attempt_marker_prevents_reuse_independently(self):
        for name in MODULE.review(self.root)["markers"]:
            with self.subTest(name=name):
                (self.root / name).touch()
                self.assertTrue(MODULE.review(self.root)["never_reuse"])
                (self.root / name).unlink()

    def test_stale_never_sent_manifest_cannot_override_send_intent(self):
        self.manifest["phone_booted"] = False
        self.write("run-manifest.json", self.manifest)
        self.write("boot-command.json", {"boot_sha256": self.manifest["boot_sha256"]})
        report = MODULE.review(self.root)
        self.assertIn("outcome unresolved", report["state"])
        self.assertTrue(report["never_reuse"])
        self.assertEqual(report["errors"], [])

    def test_dangling_attempt_marker_still_prevents_reuse(self):
        (self.root / "one-boot.lock").symlink_to(self.root / "missing")
        report = MODULE.review(self.root)
        self.assertTrue(report["never_reuse"])
        self.assertIn("attempt-latched", report["state"])

    def test_malformed_closure_remains_closed_and_fails(self):
        (self.root / "coordinator-closure.json").write_text("{")
        report = MODULE.review(self.root)
        self.assertEqual(report["state"], "closed")
        self.assertTrue(report["never_reuse"])
        self.assertTrue(report["errors"])

    def test_tampered_artifacts_and_wrong_closure_rejected(self):
        (self.root / "kernel").write_bytes(b"changed")
        self.write("coordinator-closure.json", {"boot_sha256": "wrong"})
        report = MODULE.review(self.root)
        self.assertFalse(report["artifact_hash_checks"]["kernel"])
        self.assertTrue(any("closure" in error for error in report["errors"]))

    def test_reported_authentication_requires_hash_length_and_freshness(self):
        data = b"synthetic final log"
        (self.root / "final-loader-log.txt").write_bytes(data)
        auth = {"sha256": hashlib.sha256(data).hexdigest(), "length": len(data),
                "matches_cmdline": True, "changed_from_preboot": True, "reason": 0, "code": 0}
        self.write("final-log-analysis.json", auth)
        self.assertTrue(MODULE.review(self.root)["reported_final_auth_binding_matches"])
        for key, value in (("sha256", "wrong"), ("length", 1), ("changed_from_preboot", False),
                           ("matches_cmdline", False), ("reason", 1), ("code", 1)):
            with self.subTest(key=key):
                self.write("final-log-analysis.json", dict(auth, **{key: value}))
                self.assertFalse(MODULE.review(self.root)["reported_final_auth_binding_matches"])

    def test_explicit_non_returning_record_is_honest_and_not_authenticated(self):
        data = b"final RAM log without loader return"
        (self.root / "final-loader-log.txt").write_bytes(data)
        auth = {"sha256": hashlib.sha256(data).hexdigest(), "length": len(data),
                "matches_cmdline": True, "changed_from_preboot": True,
                "authenticated_return": False, "loader_return_recorded": False,
                "reason": None, "code": None}
        self.write("final-log-analysis.json", auth)
        report = MODULE.review(self.root)
        self.assertEqual(report["errors"], [])
        self.assertFalse(report["reported_final_auth_binding_matches"])
        for key, value in (("sha256", "wrong"), ("reason", 0), ("code", 0),
                           ("loader_return_recorded", True)):
            with self.subTest(key=key):
                self.write("final-log-analysis.json", dict(auth, **{key: value}))
                self.assertFalse(MODULE.review(self.root)["errors"] == []) if key == "sha256" else \
                    self.assertTrue(MODULE.review(self.root)["errors"])

    def test_observer_claim_alone_cannot_qualify_ui(self):
        self.write("observer-events.jsonl", {"settings_cycles": 10, "ui_qualified": True,
                                              "smooth_responsiveness_qualified": False,
                                              "note": "private text"})
        report = MODULE.review(self.root)
        self.assertEqual(report["ui_qualification"], "not established by this tool")
        self.assertNotIn("note", report["observer_reports"][0])
        self.assertFalse(report["observer_reports"][0]["smooth_responsiveness_qualified"])

    def test_malformed_observer_and_missing_manifest_fail(self):
        (self.root / "observer-events.jsonl").write_text("[]\n")
        (self.root / "run-manifest.json").unlink()
        self.assertGreaterEqual(len(MODULE.review(self.root)["errors"]), 2)


if __name__ == "__main__":
    unittest.main()
