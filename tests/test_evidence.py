import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from evidence import compare, digest, main, make_record, read_manifest


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "record.txt"
        self.path.write_text("Example meeting agenda\n", encoding="utf-8")
        self.source = "https://example.org/agenda"
        self.output = self.path.with_suffix(".json")

    def record(self):
        return make_record(self.path, self.source, "Example", observed="2026-12-28T22:00:00Z")

    def test_hash(self):
        self.assertEqual(len(digest(self.path)), 64)
        self.assertEqual(self.record()["sha256"], digest(self.path))

    def test_changed_and_unchanged(self):
        old = self.record()
        self.assertFalse(compare(old, self.record())["content_changed"])
        self.path.write_text("Revised agenda\n", encoding="utf-8")
        self.assertTrue(compare(old, self.record())["content_changed"])

    def test_different_sources_rejected(self):
        old = self.record()
        with self.assertRaises(ValueError):
            compare(old, {**old, "source": "https://example.org/other"})

    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            make_record(self.path, self.source, "Example", observed="2026-12-28T22:00:00")

    def test_url_hygiene(self):
        for bad in ("file:///secret", "https://user:pass@example.org", "https://example.org/?token=123", "https://example.org/#secret"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                make_record(self.path, bad, "Example")

    def test_manifest_validated(self):
        self.output.write_text(json.dumps(self.record()), encoding="utf-8")
        self.assertEqual(read_manifest(self.output)["source"], self.source)
        self.output.write_text('{"schema":1}', encoding="utf-8")
        with self.assertRaises(ValueError):
            read_manifest(self.output)

    def test_cli_capture_verify_and_no_overwrite(self):
        args = ["capture", str(self.path), "--source", self.source, "--title", "Example", "--output", str(self.output)]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args), 2)
            self.assertEqual(main(["verify", str(self.path), str(self.output)]), 0)
            self.path.write_text("Different", encoding="utf-8")
            self.assertEqual(main(["verify", str(self.path), str(self.output)]), 1)


if __name__ == "__main__":
    unittest.main()
