import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


REPOSITORY = Path(__file__).resolve().parents[1]
CLI = REPOSITORY / "skills/share-context/scripts/cntx_bundle.py"
TRANSCRIPT = [
    {"role": "user", "text": "Grüße! Please check the manifest."},
    {"role": "assistant", "text": "The file is ready.", "phase": "final"},
]
ATTACHMENT = bytes(range(256))
NEXT_ACTION = "Review the manifest before dispatch."


class BundleTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.transcript = self.directory / "input.json"
        self.transcript.write_text(json.dumps(TRANSCRIPT), encoding="utf-8")
        self.attachment = self.directory / "sample.bin"
        self.attachment.write_bytes(ATTACHMENT)
        self.bundle = self.directory / "handoff.cntx"
        self.restored = self.directory / "restored"

    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, "-B", str(CLI), *map(str, arguments)],
            cwd=self.directory,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def pack(self):
        result = self.run_cli(
            "pack", self.transcript, "--output", self.bundle, "--title", "Dispatch demo",
            "--resume", NEXT_ACTION, "--file", self.attachment,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(self.bundle.read_bytes())

    def replace_bundle(self, bundle):
        self.bundle.write_text(json.dumps(bundle), encoding="utf-8")

    def assert_bundle_rejected(self):
        inspection = self.run_cli("inspect", self.bundle)
        self.assertNotEqual(inspection.returncode, 0, inspection.stdout)
        result = self.run_cli("restore", self.bundle, self.restored)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse(self.restored.exists())

    def test_pack_inspect_and_restore_exact_transcript_and_attachment(self):
        bundle = self.pack()
        self.assertEqual(bundle["format"], "cntx")
        self.assertEqual(bundle["version"], "0.2")
        self.assertEqual(bundle["kind"], "session-bundle")
        entry, = bundle["manifest"]["files"]
        self.assertEqual(entry["original_filename"], self.attachment.name)
        self.assertEqual(entry["byte_length"], len(ATTACHMENT))
        self.assertEqual(entry["sha256"], hashlib.sha256(ATTACHMENT).hexdigest())
        self.assertEqual(base64.b64decode(bundle["blobs"][entry["sha256"]]), ATTACHMENT)

        inspection = self.run_cli("inspect", self.bundle)
        self.assertEqual(inspection.returncode, 0, inspection.stderr)
        self.assertIsInstance(json.loads(inspection.stdout), dict)

        result = self.run_cli("restore", self.bundle, self.restored)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.restored / "attachments" / self.attachment.name).read_bytes(), ATTACHMENT)
        transcript = json.loads((self.restored / "transcript.json").read_bytes())
        self.assertEqual([(entry["role"], entry["text"]) for entry in transcript],
                         [(entry["role"], entry["text"]) for entry in TRANSCRIPT])
        self.assertEqual(transcript[1]["phase"], "final")
        self.assertEqual(json.loads((self.restored / "resume.json").read_bytes())["next"], NEXT_ACTION)

    def test_rejects_hash_mismatch_before_writing_any_files(self):
        bundle = self.pack()
        entry, = bundle["manifest"]["files"]
        bundle["blobs"][entry["sha256"]] = base64.b64encode(bytes(reversed(ATTACHMENT))).decode("ascii")
        self.replace_bundle(bundle)
        self.assert_bundle_rejected()

    def test_restores_published_demo(self):
        demo = REPOSITORY / "examples/packing-demo.cntx"
        inspection = self.run_cli("inspect", demo)
        self.assertEqual(inspection.returncode, 0, inspection.stderr)
        result = self.run_cli("restore", demo, self.restored)
        self.assertEqual(result.returncode, 0, result.stderr)
        restored_checkpoint = self.restored / "attachments/packing-demo.cntx.json"
        self.assertEqual(
            hashlib.sha256(restored_checkpoint.read_bytes()).hexdigest(),
            "0bef00a68de3afa8389058792877bfc110e7c3bd51086e30ebc707120a10e62b",
        )

    def test_rejects_unreferenced_blob_even_with_a_valid_checksum(self):
        bundle = self.pack()
        extra = b"Unlisted data."
        bundle["blobs"][hashlib.sha256(extra).hexdigest()] = base64.b64encode(extra).decode("ascii")
        self.replace_bundle(bundle)
        self.assert_bundle_rejected()

    def test_rejects_filenames_with_path_components(self):
        bundle = self.pack()
        entry, = bundle["manifest"]["files"]
        for name in ("nested/sample.bin", r"nested\sample.bin"):
            with self.subTest(filename=name):
                entry["original_filename"] = name
                self.replace_bundle(bundle)
                self.assert_bundle_rejected()

    def test_rejects_duplicate_keys(self):
        bundle = self.pack()
        duplicate = json.dumps(bundle)[:-1] + ', "format": "cntx"}'
        self.assertEqual(json.loads(duplicate), bundle)
        self.bundle.write_text(duplicate, encoding="utf-8")
        self.assert_bundle_rejected()

    def test_rejects_invalid_unicode_before_writing_any_files(self):
        bundle = self.pack()
        bundle["coverage"]["invalid_text"] = "\ud800"
        self.replace_bundle(bundle)
        self.assert_bundle_rejected()

    def test_rejects_out_of_range_numbers_before_writing_any_files(self):
        bundle = self.pack()
        raw = json.dumps(bundle)[:-1] + ', "extra": 1e999}'
        self.bundle.write_text(raw, encoding="utf-8")
        self.assert_bundle_rejected()

    def test_restore_refuses_to_overwrite_existing_directory(self):
        self.pack()
        self.restored.mkdir()
        marker = self.restored / "marker.txt"
        marker.write_text("Existing data", encoding="utf-8")
        result = self.run_cli("restore", self.bundle, self.restored)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(list(self.restored.iterdir()), [marker])
        self.assertEqual(marker.read_text(encoding="utf-8"), "Existing data")

    def test_pack_rejects_nonconversation_roles(self):
        self.transcript.write_text(
            json.dumps([{"role": "system", "text": "This is fixture data."}]),
            encoding="utf-8",
        )
        result = self.run_cli(
            "pack", self.transcript, "--output", self.bundle, "--title", "Dispatch demo",
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse(self.bundle.exists())


if __name__ == "__main__":
    unittest.main()
