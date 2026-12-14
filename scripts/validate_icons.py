"""Validate the tracked SVGs and icons.manifest.json.

Extracted verbatim (check for check) from the inline Python that used to
live in .github/workflows/ci.yml. Usage:

    python scripts/validate_icons.py [ROOT]

ROOT defaults to the repository root (the parent of this script's
directory). Exits 0 when every check passes, 1 with one line per
problem otherwise. Standard library only.
"""

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.svg$")

# The manifest schema documented in README.md/AGENTS.md: every row carries
# one of these categories. (The original inline YAML did not check this;
# the extraction brief lists the category enum among the checks to
# preserve, so it is enforced here.)
CATEGORIES = frozenset({"app-mark", "brand", "role"})

MANIFEST_NAME = "icons.manifest.json"


def collect_files(root):
    """Tracked *.svg paths relative to root, as `git ls-files` reports them.

    The YAML original ran `git ls-files -z '*.svg'` in the working
    directory. Outside a git work tree (e.g. a test fixture directory)
    that fails, so fall back to the *.svg files present under the root.
    """
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "*.svg"],
            cwd=str(root),
            capture_output=True,
        )
    except OSError:
        result = None
    if result is not None and result.returncode == 0:
        raw = result.stdout.decode("utf-8")
        return sorted(path for path in raw.split("\0") if path)
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.svg"))


def _validate(root):
    """Return (errors, files): every problem found under root."""
    root = Path(root)
    files = collect_files(root)

    errors = []
    seen = {}
    for path in files:
        if not NAME_RE.match(path):
            errors.append(
                f"{path}: filename must match {NAME_RE.pattern}"
            )
        key = path.lower()
        if key in seen:
            errors.append(
                f"{path}: case-insensitive duplicate of {seen[key]}"
            )
        else:
            seen[key] = path
        try:
            ET.parse(str(root / path))
        except ET.ParseError as exc:
            errors.append(f"{path}: not well-formed XML: {exc}")

    manifest_path = MANIFEST_NAME
    manifest_file = root / manifest_path
    manifest = None
    manifest_loaded = False
    try:
        with open(manifest_file, encoding="utf-8") as fh:
            manifest = json.load(fh)
        manifest_loaded = True
    except FileNotFoundError:
        errors.append(f"{manifest_path}: manifest is missing")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{manifest_path}: cannot parse manifest: {exc}")

    entries = []
    manifest_usable = False
    if isinstance(manifest, dict):
        entries = manifest.get("icons")
        if isinstance(entries, list):
            manifest_usable = True
        else:
            errors.append(
                f"{manifest_path}: top-level 'icons' must be a list"
            )
            entries = []
    elif manifest_loaded:
        errors.append(
            f"{manifest_path}: top-level value must be an object"
            " with an 'icons' list"
        )

    manifest_by_name = {}
    if manifest_usable:
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(
                entry.get("filename"), str
            ):
                errors.append(
                    f"{manifest_path}: every entry must be an object"
                    " with a string 'filename'"
                )
                continue
            name = entry["filename"]
            category = entry.get("category")
            if category not in CATEGORIES:
                errors.append(
                    f"{name}: invalid category {category!r}"
                    f" (must be one of: {', '.join(sorted(CATEGORIES))})"
                )
            if name in manifest_by_name:
                errors.append(f"{name}: duplicate manifest row")
            else:
                manifest_by_name[name] = entry
        tracked = set(files)
        for name in sorted(manifest_by_name):
            if name not in tracked:
                errors.append(
                    f"{name}: in icons.manifest.json but no tracked"
                    " SVG file"
                )
        for path in files:
            if path not in manifest_by_name:
                errors.append(
                    f"{path}: tracked SVG has no row in"
                    " icons.manifest.json"
                )
        for name, entry in manifest_by_name.items():
            partner = entry.get("lightPair")
            if partner is None:
                continue
            if not isinstance(partner, str) or not partner:
                errors.append(
                    f"{name}: lightPair must be a non-empty string"
                )
                continue
            if partner not in tracked:
                errors.append(
                    f"{name}: lightPair '{partner}' has no tracked"
                    " SVG file"
                )
                continue
            partner_entry = manifest_by_name.get(partner)
            if partner_entry is None:
                errors.append(
                    f"{name}: lightPair '{partner}' has no row in"
                    " icons.manifest.json"
                )
            elif partner_entry.get("lightPair") != name:
                errors.append(
                    f"{name}: lightPair '{partner}' is not reciprocal"
                )

    return errors, files


def validate(root):
    """Return the list of validation problems under root ([] = valid)."""
    errors, _files = _validate(root)
    return errors


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) > 1:
        print(
            "usage: python scripts/validate_icons.py [ROOT]",
            file=sys.stderr,
        )
        return 2
    if args:
        root = Path(args[0])
    else:
        root = Path(__file__).resolve().parent.parent
    if not root.is_dir():
        print(f"FAIL: root is not a directory: {root}")
        return 1
    errors, files = _validate(root)
    if errors:
        print(f"FAIL: {len(errors)} problem(s) across {len(files)} SVG(s)")
        for error in errors:
            print(f"  {error}")
        return 1
    print(f"OK: {len(files)} SVG(s) checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
