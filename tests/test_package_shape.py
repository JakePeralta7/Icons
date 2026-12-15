"""Tests for the published package shape (stdlib unittest only).

Covers package.json (name/version/publishConfig/files/exports), .npmrc,
and static assertions on .github/workflows/publish.yml (SHA pins, minimal
permissions, tag trigger, tag<->version gate, and full ci.yml parity:
every ci.yml `run:` gate appears in publish.yml before `npm publish`).

Run from the repository root:  python -m unittest discover -s tests -v
"""

import fnmatch
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"


def load_package():
    return json.loads((ROOT / "package.json").read_text(encoding="utf-8"))


def load_manifest():
    return json.loads((ROOT / "icons.manifest.json").read_text(encoding="utf-8"))


def workflow_text(name):
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def ci_gate_commands():
    """Every `run:` command in ci.yml, in order (the publish gate set)."""
    return re.findall(r"(?m)^\s+run:\s+(.+?)\s*$", workflow_text("ci.yml"))


class PackageJsonTest(unittest.TestCase):
    def setUp(self):
        self.pkg = load_package()

    def test_name_and_version(self):
        self.assertEqual(self.pkg["name"], "@jakeperalta7/icons")
        self.assertEqual(self.pkg["version"], "1.0.0")

    def test_not_private_and_no_dependencies(self):
        self.assertNotIn("private", self.pkg)
        for field in (
            "dependencies",
            "devDependencies",
            "peerDependencies",
            "optionalDependencies",
        ):
            self.assertNotIn(field, self.pkg)

    def test_publish_config_is_public_github_packages(self):
        self.assertEqual(
            self.pkg["publishConfig"],
            {"registry": "https://npm.pkg.github.com", "access": "public"},
        )

    def test_license_and_repository_mirror_repo(self):
        self.assertEqual(self.pkg["license"], "MIT")
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(license_text.startswith("MIT License"), license_text[:40])
        self.assertEqual(
            self.pkg["repository"]["url"],
            "git+https://github.com/JakePeralta7/Icons.git",
        )

    def test_files_ship_every_manifest_icon_and_nothing_else(self):
        files = self.pkg["files"]
        # Shipped assets only: root SVGs + manifest (npm always adds
        # package.json/README/LICENSE on top of the `files` whitelist).
        self.assertLessEqual(set(files), {"*.svg", "icons.manifest.json"})
        self.assertIn("icons.manifest.json", files)
        manifest_names = [row["filename"] for row in load_manifest()["icons"]]
        for name in manifest_names:
            self.assertTrue(
                (ROOT / name).is_file(), f"manifest icon missing on disk: {name}"
            )
            self.assertTrue(
                any(fnmatch.fnmatch(name, pattern) for pattern in files),
                f"{name} is not covered by package.json files: {files}",
            )

    def test_exports_cover_consumer_paths_and_resolve(self):
        # Consumer evidence (sharedIconsPlugin iconsDir + host registries):
        # top-level *.svg files and icons.manifest.json at the package
        # root, plus package.json. No root "." JS entry is invented.
        exports = self.pkg["exports"]
        self.assertEqual(
            set(exports),
            {"./*.svg", "./icons.manifest.json", "./package.json"},
        )
        self.assertEqual(exports["./icons.manifest.json"], "./icons.manifest.json")
        self.assertEqual(exports["./package.json"], "./package.json")
        self.assertEqual(exports["./*.svg"], "./*.svg")
        for target in exports.values():
            if "*" in target:
                continue
            self.assertTrue(
                (ROOT / target.removeprefix("./")).is_file(),
                f"exports target does not exist: {target}",
            )
        # Every manifest SVG resolves through the ./*.svg pattern.
        for row in load_manifest()["icons"]:
            self.assertTrue((ROOT / row["filename"]).is_file(), row["filename"])

    def test_manifest_rows_match_root_svgs(self):
        on_disk = sorted(p.name for p in ROOT.glob("*.svg"))
        in_manifest = sorted(
            row["filename"] for row in load_manifest()["icons"]
        )
        self.assertEqual(on_disk, in_manifest)
        self.assertEqual(len(on_disk), 62)


class NpmrcTest(unittest.TestCase):
    def test_scoped_registry_and_env_token_only(self):
        text = (ROOT / ".npmrc").read_text(encoding="utf-8")
        self.assertIn("@jakeperalta7:registry=https://npm.pkg.github.com/", text)
        tokens = re.findall(r"_authToken=(\S+)", text)
        self.assertEqual(tokens, ["${NODE_AUTH_TOKEN}"])


class PublishWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.text = workflow_text("publish.yml")

    def test_all_actions_sha_pinned_with_version_comment(self):
        uses = re.findall(r"(?m)^\s+-?\s*uses:\s*(\S+)(.*)$", self.text)
        self.assertTrue(uses, "no action steps found in publish.yml")
        for action, comment in uses:
            self.assertRegex(
                action,
                r"^[^@\s]+@[0-9a-f]{40}$",
                f"action not pinned to a full commit SHA: {action}",
            )
            self.assertRegex(
                comment.strip(),
                r"^# v\d+$",
                f"missing version comment for pinned action: {action}",
            )

    def test_minimal_permissions(self):
        block = re.search(
            r"(?ms)^permissions:\n(.*?)(?=^\S)", self.text
        ).group(1)
        entries = dict(
            re.findall(r"(?m)^\s{2}(\w+):\s*(\S+)\s*$", block)
        )
        self.assertEqual(
            entries, {"contents": "read", "packages": "write"}
        )

    def test_tag_trigger_and_no_cancel(self):
        self.assertIn('- "v*"', self.text)
        self.assertIn("cancel-in-progress: false", self.text)
        self.assertRegex(self.text, r"(?m)^\s+timeout-minutes:\s*\d+\s*$")

    def test_tag_version_gate_and_registry(self):
        self.assertIn("Verify tag matches package.json version", self.text)
        self.assertIn('tag_version="${GITHUB_REF_NAME#v}"', self.text)
        self.assertIn('registry-url: "https://npm.pkg.github.com"', self.text)

    def test_every_ci_gate_runs_before_publish(self):
        gates = ci_gate_commands()
        self.assertTrue(gates, "no ci.yml gate commands found")
        publish_at = self.text.index("run: npm publish")
        for command in gates:
            self.assertIn(command, self.text)
            self.assertLess(
                self.text.index(command),
                publish_at,
                f"ci gate runs only after publish: {command}",
            )
        self.assertTrue(
            self.text[publish_at + len("run: "):].startswith("npm publish")
        )
        token_at = self.text.index("NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}")
        self.assertLess(token_at, publish_at)


class ChangelogTest(unittest.TestCase):
    def test_first_registry_release_entry(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [1.0.0]", text)
        self.assertIn("@jakeperalta7/icons@1.0.0", text)


if __name__ == "__main__":
    unittest.main()