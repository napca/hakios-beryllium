#!/usr/bin/env python3
"""Public source re-export is idempotent and leaves the source/index untouched."""
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("export_source", ROOT / "tools/prepare/export-source.py")
EXPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXPORT)


class Sanitization(unittest.TestCase):
    def test_final_writer_keeps_part_header_and_removes_private_ids(self):
        path = "arch/arm64/boot/src/oops_final.c"
        source = ("/* Part of the loader (included by loader.c, not compiled alone): final record. */\n"
                  "#ifdef HAKIOS_LOADER_OOPS_FINAL\n"
                  "static const efi_guid disk = { 1, 2, 3, { 4, 5 } };\n#endif\n")
        public = EXPORT.sanitize(path, source)
        self.assertTrue(public.startswith(source.splitlines()[0] + "\n"))
        self.assertIn("efi_guid disk = {0}", public)
        self.assertIn("&& defined(HAKIOS_OOPS_DEVICE_CONFIGURED)", public)
        self.assertEqual(public.count(EXPORT.FINAL_EXPORT_NOTICE), 1)
        self.assertEqual(EXPORT.sanitize(path, public), public)

    def test_public_fixture_can_be_exported_again(self):
        path = "workbench/loader_oops_final_test.c"
        source = "static efi_guid disk_guid = { 1, 2, 3, { 4, 5 } };\n"
        public = EXPORT.sanitize(path, source)
        self.assertEqual(public.count("#define HAKIOS_OOPS_DEVICE_CONFIGURED 1"), 1)
        self.assertEqual(EXPORT.sanitize(path, public), public)
        public_ufs = ('void scenario(void) {\n'
                      '\tCHECK(!windows && !thread_count && ufs_write_part == -1,\n'
                      '\t    "unconfigured public POCO logger must refuse: %s", log_text);\n}\n')
        self.assertEqual(EXPORT.sanitize("workbench/ufs_discovery_test.c", public_ufs), public_ufs)

    def test_private_board_identity_and_paths_are_removed(self):
        public = EXPORT.sanitize("board.dts", 'unique-guid = "secret-guid";\n'
                                 '// /home/example/private poco-f1-TESTUNIT-persistent\n')
        self.assertNotIn("secret-guid", public)
        self.assertNotIn("/home/example", public)
        self.assertNotIn("TESTUNIT", public)


class ExportIsolation(unittest.TestCase):
    def test_reviewed_docs_included_and_index_preserved(self):
        with tempfile.TemporaryDirectory(prefix="export-source-", dir="/tmp/opencode") as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir()
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            def git(*args):
                return subprocess.check_output(["git", "-C", str(source), *args])
            (source / "driver.c").write_text("old\n")
            git("add", ".")
            git("-c", "user.name=Export test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "baseline")
            baseline = git("rev-parse", "HEAD").decode().strip()
            (source / "driver.c").write_text("staged\n")
            git("add", "driver.c")
            (source / "driver.c").write_text("working\n")
            (source / "Documentation").mkdir()
            (source / "Documentation/boot-args.md").write_text("public generated reference\n")
            (source / "Documentation/private-run.md").write_text("private observation\n")
            board = source / "arch/arm64/boot/dts/beryllium"
            board.mkdir(parents=True)
            (board / "board.dts").write_text('unique-guid = "private-board-guid";\n')
            before = {"status": git("status", "--porcelain"), "head": git("rev-parse", "HEAD"),
                      "index": (source / ".git/index").read_bytes(), "diff": git("diff")}
            result = EXPORT.export(source, baseline, output, "kernel.patch")
            self.assertEqual({r["path"] for r in result["files"]},
                             {"driver.c", "Documentation/boot-args.md"})
            self.assertNotIn(b"private observation", (output / result["patch"]).read_bytes())
            self.assertNotIn(b"private-board-guid", (output / result["patch"]).read_bytes())
            self.assertEqual(before, {"status": git("status", "--porcelain"),
                             "head": git("rev-parse", "HEAD"), "index": (source / ".git/index").read_bytes(),
                             "diff": git("diff")})
            self.assertEqual(result["patch_sha256"],
                             hashlib.sha256((output / result["patch"]).read_bytes()).hexdigest())
            (source / "dangling.c").symlink_to("absent.c")
            with self.assertRaisesRegex(ValueError, "not a regular source file"):
                EXPORT.export(source, baseline, root / "bad-output", "kernel.patch")


if __name__ == "__main__":
    unittest.main()
