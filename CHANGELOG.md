# Changelog

All notable changes to `@jakeperalta7/icons` are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/).

This icon set is consumed from source via git submodule, so host apps pin it by
commit SHA (or a git tag) rather than by a published npm version. The version
heading below names the changelog entry; the pin is the SHA/tag. From 1.0.0
the set is also published publicly to GitHub Packages as
`@jakeperalta7/icons`; submodule pinning remains in effect until
each host migrates to the registry.

## [Unreleased]

## [1.0.0] - 2026-12-15

### Added

- First registry-published release: `@jakeperalta7/icons@1.0.0` is published
  publicly on GitHub Packages (`npm.pkg.github.com`) by the new tag-triggered
  `.github/workflows/publish.yml` — a `v*` tag must match `package.json`
  `version` exactly, and the full CI gate set (SVG/manifest validation plus
  the unittest suite) runs before `npm publish`. Hosts still consuming via
  git submodule are unaffected; each migrates submodule→registry in its own
  follow-up task (see "Consuming from the registry" in the README).
- Package shape: the tarball ships the same tree hosts already consume from
  the submodule — the 62 tracked SVGs at the package root plus
  `icons.manifest.json` — with exports for `./<name>.svg`,
  `./icons.manifest.json`, and `./package.json`, so a host's
  `sharedIconsPlugin` `iconsDir` can point at the installed package root
  with no config-shape change. No dependencies, no build step.
- Validation tooling gates the release: `scripts/validate_icons.py`
  cross-validates every tracked SVG against `icons.manifest.json`
  (well-formed XML, filename rules, reciprocal `lightPair` rows), and the
  unittest suite in `tests/` now also asserts the published package shape.

[Unreleased]: https://github.com/JakePeralta7/Icons/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/JakePeralta7/Icons/releases/tag/v1.0.0
