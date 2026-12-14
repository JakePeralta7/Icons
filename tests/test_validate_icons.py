"""Tests for scripts/validate_icons.py (stdlib unittest only).

Fixtures are tiny inline SVG/manifest strings built in temp dirs.
Run from the repository root:  python -m unittest discover -s tests -v
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "validate_icons.py"
_spec = importlib.util.spec_from_file_location("validate_icons", SCRIPT)
validate_icons = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_icons)

VALID_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"></svg>'
BROKEN_SVG = "<svg><unclosed>"


class ValidateIconsTest(unittest.TestCase):
    def make_tree(self, files, manifest):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for name, text in files.items():
            (root / name).write_text(text, encoding="utf-8")
        if manifest is not None:
            if isinstance(manifest, str):
                payload = manifest
            else:
                payload = json.dumps({"version": 1, "icons": manifest})
            (root / "icons.manifest.json").write_text(payload, encoding="utf-8")
        return root

    def errors_for(self, files, manifest):
        return validate_icons.validate(self.make_tree(files, manifest))

    def test_valid_tree_passes(self):
        errors = self.errors_for(
            {"alpha.svg": VALID_SVG, "alpha-light.svg": VALID_SVG},
            [
                {"filename": "alpha.svg", "category": "brand",
                 "lightPair": "alpha-light.svg"},
                {"filename": "alpha-light.svg", "category": "brand",
                 "lightPair": "alpha.svg"},
            ],
        )
        self.assertEqual(errors, [])

    def test_valid_tree_all_categories_pass(self):
        errors = self.errors_for(
            {"a.svg": VALID_SVG, "b.svg": VALID_SVG, "c.svg": VALID_SVG},
            [
                {"filename": "a.svg", "category": "brand"},
                {"filename": "b.svg", "category": "role"},
                {"filename": "c.svg", "category": "app-mark"},
            ],
        )
        self.assertEqual(errors, [])

    def test_bad_filename_fails(self):
        errors = self.errors_for(
            {"Bad_Name.svg": VALID_SVG},
            [{"filename": "Bad_Name.svg", "category": "brand"}],
        )
        self.assertTrue(any("filename must match" in e for e in errors), errors)

    def test_malformed_xml_fails(self):
        errors = self.errors_for(
            {"broken.svg": BROKEN_SVG},
            [{"filename": "broken.svg", "category": "brand"}],
        )
        self.assertTrue(any("not well-formed XML" in e for e in errors), errors)

    def test_manifest_row_missing_for_file_fails(self):
        errors = self.errors_for({"orphan.svg": VALID_SVG}, [])
        self.assertTrue(any("has no row in" in e for e in errors), errors)

    def test_manifest_row_for_missing_file_fails(self):
        errors = self.errors_for(
            {}, [{"filename": "ghost.svg", "category": "brand"}]
        )
        self.assertTrue(any("but no tracked SVG file" in e for e in errors), errors)

    def test_duplicate_manifest_row_fails(self):
        row = {"filename": "dup.svg", "category": "brand"}
        errors = self.errors_for({"dup.svg": VALID_SVG}, [row, dict(row)])
        self.assertTrue(any("duplicate manifest row" in e for e in errors), errors)

    def test_invalid_category_fails(self):
        for bad in ("logo", "BRAND", "", None, 42):
            with self.subTest(category=bad):
                row = {"filename": "a.svg"}
                if bad is not None:
                    row["category"] = bad
                errors = self.errors_for({"a.svg": VALID_SVG}, [row])
                self.assertTrue(any("invalid category" in e for e in errors), errors)

    def test_broken_lightpair_non_reciprocal_fails(self):
        errors = self.errors_for(
            {"alpha.svg": VALID_SVG, "alpha-light.svg": VALID_SVG},
            [
                {"filename": "alpha.svg", "category": "brand",
                 "lightPair": "alpha-light.svg"},
                {"filename": "alpha-light.svg", "category": "brand"},
            ],
        )
        self.assertTrue(any("is not reciprocal" in e for e in errors), errors)

    def test_broken_lightpair_missing_target_fails(self):
        with self.subTest(case="no tracked file"):
            errors = self.errors_for(
                {"alpha.svg": VALID_SVG},
                [{"filename": "alpha.svg", "category": "brand",
                  "lightPair": "ghost-light.svg"}],
            )
            self.assertTrue(
                any("has no tracked SVG file" in e for e in errors), errors
            )
        with self.subTest(case="empty string"):
            errors = self.errors_for(
                {"alpha.svg": VALID_SVG},
                [{"filename": "alpha.svg", "category": "brand", "lightPair": ""}],
            )
            self.assertTrue(
                any("lightPair must be a non-empty string" in e for e in errors),
                errors,
            )

    def test_non_object_top_level_fails(self):
        for raw in ("null", "[1, 2]", '"text"'):
            with self.subTest(manifest=raw):
                errors = self.errors_for({}, raw)
                self.assertTrue(
                    any("top-level value must be an object" in e for e in errors),
                    errors,
                )

    def test_main_exit_codes(self):
        good = self.make_tree(
            {"a.svg": VALID_SVG},
            [{"filename": "a.svg", "category": "role"}],
        )
        self.assertEqual(validate_icons.main([str(good)]), 0)
        bad = self.make_tree({"a.svg": BROKEN_SVG}, [])
        self.assertEqual(validate_icons.main([str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()