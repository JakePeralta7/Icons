# Icons

Shared SVG assets, consumed as the `web/icons` Git submodule and served from
the repository root.

## Layout

All SVGs live in the repository root with globally unique filenames. There are no
app-specific or category subdirectories.

```text
Icons/
  *.svg
  icons.manifest.json
  README.md
  LICENSE
```

Because the assets are served from the repository root by consumers, a new
icon must not reuse an existing filename. For shared brands, keep one canonical
file and point every consumer at it. If genuinely different artwork must
coexist, prefix the collision (for example, `service-github.svg`) and explain
the reason in the commit message.

## Manifest

`icons.manifest.json` is the registry of the served set: one row per tracked
SVG, each with its `filename` and `category` (`brand`, `role`, or
`app-mark`). Presence in the manifest means the icon is served. Rows for
`-light` variants and their base files name each other in `lightPair`; the
pairing must be reciprocal. `license` and `provenance` appear on a row only
where documented — otherwise they are absent rather than guessed (provenance
otherwise lives in the commit message).

CI validates the manifest against the tracked files and fails, naming the
offending file, when a row has no tracked file, a tracked file has no row, a
row is duplicated, or a `lightPair` target is missing or not reciprocal. When
adding or removing an icon, update the manifest in the same change. Run the
same check locally with `python scripts/validate_icons.py`, and its tests
with `python -m unittest discover -s tests -v`.

## Consumers

Consumers pin this repository as a submodule at `web/icons`. The authoritative
consumer set is each consumer's `.gitmodules` — this README does not enumerate
consumers, so check there for who pins this repository and at what commit:

```bash
git submodule add https://github.com/JakePeralta7/Icons.git web/icons
```

Each consumer registers a small Vite plugin that serves and emits only the SVGs
from `web/icons` (not the submodule's `.git` directory or docs), so files are
available as:

```text
/<filename>.svg
```

Adding or replacing an icon requires:

1. Adding a uniquely named SVG here, with its row in `icons.manifest.json`.
2. Updating the consumer's icon registry or URL helper where applicable.
3. Including provenance in the commit message for third-party artwork.
4. Committing this repo first, then advancing each consumer's submodule pin to
   that commit, deliberately, one app at a time.
