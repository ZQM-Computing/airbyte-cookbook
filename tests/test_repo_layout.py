"""Minimal validation for repository layout and license notice."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RepoLayoutTest(unittest.TestCase):
    def test_readme_and_license_present(self):
        for name in ("README.md", "LICENSE"):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file(), f"missing {name}")

    def test_license_is_full_mit(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Permission is hereby granted, free of charge", text)
        self.assertIn("THE SOFTWARE IS PROVIDED", text)


if __name__ == "__main__":
    unittest.main()
