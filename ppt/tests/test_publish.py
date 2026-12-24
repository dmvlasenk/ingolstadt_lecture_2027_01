"""Tests of ppt/scripts/publish.py, run as a user would run it."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "publish.py"
TARGET = Path("cv_bewerbung/current/2026_10_ingolstadt/probe_vorlesung")


def publish(drive):
    env = {k: v for k, v in os.environ.items() if k.upper() != "GOOGLE_DRIVE"}
    if drive is not None:
        env["GOOGLE_DRIVE"] = str(drive)
    return subprocess.run([sys.executable, str(SCRIPT), "--deck", "Contract"],
                          env=env, capture_output=True, text=True)


class PublishTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.drive = Path(temp.name)

    def test_copies_deck_into_folder_below_google_drive(self):
        (self.drive / TARGET).mkdir(parents=True)
        result = publish(f"{self.drive}{os.sep}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.drive / TARGET / "Contract.pptx").is_file())

    def test_fails_when_variable_is_missing_or_blank(self):
        for value in (None, "", "  "):
            with self.subTest(value=value):
                result = publish(value)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("environment variable GOOGLE_DRIVE is not set", result.stderr)

    def test_fails_when_target_folder_does_not_exist(self):
        result = publish(self.drive)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("is not a folder", result.stderr)


if __name__ == "__main__":
    unittest.main()
