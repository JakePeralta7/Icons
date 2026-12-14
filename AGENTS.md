# AGENTS.md

## Purpose

This repository is the shared SVG icon set consumed by four apps: `ampy3`,
`dossier`, `mcp-gateway`, and `plogger`. Each app adds this repository as a
submodule at `web/icons`, so every file here is part of those apps' asset
surface: renames, removals, and artwork changes can break consumers.

## Repository layout

- All SVGs live at the repository root. There are no app-specific or category
  subdirectories.
- `README.md`, `LICENSE`, `icons.manifest.json`, and `.gitattributes` sit at
  the root alongside the SVGs. `icons.manifest.json` is the registry of the
  served set: one row per tracked SVG.
- The set currently contains 62 tracked SVGs (`git ls-files '*.svg'`).

## Conventions

- Filenames are globally unique, lower-case, and kebab-cased:
  `^[a-z0-9]+(-[a-z0-9]+)*\.svg$`. Names must also be unique
  case-insensitively.
- Do not reuse an existing filename for different artwork. For shared brands,
  keep one canonical file (for example `github.svg`) and point every consumer
  at it.
- If genuinely different artwork must coexist, prefix the collision (for
  example `service-github.svg`) and explain the reason in the commit message.
- `-light` variants are alternate artwork paired with an unsuffixed base file:
  `aws`/`aws-light`, `github`/`github-light`, `kafka`/`kafka-light`,
  `minio`/`minio-light`, `mysql`/`mysql-light`, `notion`/`notion-light`,
  `openai`/`openai-light`. The pairing is data, not convention alone: each
  partner's row in `icons.manifest.json` names the other in `lightPair`, and
  CI requires the pairing to be reciprocal. Update the pair (and its
  `lightPair` rows) together when a brand changes.
- Names in use cover brands (`aws`, `docker`, `github`), roles and concepts
  (`agent`, `audit`, `cache`, `database`, `server`, `tool`), and app marks
  (`logo.svg`, `logo-mark.svg`, `favicon.svg`). Each manifest row records its
  category as one of `brand`, `role`, or `app-mark`. Rows carry `license` or
  `provenance` only where that is documented; when it is not, the field is
  absent rather than guessed (provenance otherwise lives in the commit
  message, below).
- Include provenance in the commit message for third-party artwork.

## Verification

There is no build step. CI (`.github/workflows/ci.yml`) runs on pushes and pull
requests and fails when:

- a tracked `*.svg` is not well-formed XML;
- a filename does not match `^[a-z0-9]+(-[a-z0-9]+)*\.svg$`;
- two tracked filenames collide case-insensitively;
- `icons.manifest.json` does not parse, a tracked SVG has no manifest row (or
  a row has no tracked file, or a row is duplicated, or a row's `category` is
  not `brand`, `role`, or `app-mark`), or a `lightPair` target is missing or
  not reciprocal.

The check (`scripts/validate_icons.py`, run by CI) uses only the Python
standard library, so it can be run locally from the repository root with
`python3` (as in CI) or `python` (Windows). Its tests
(`tests/test_validate_icons.py`) run with
`python -m unittest discover -s tests -v`.

## Consumption

- Consumers pin this repository as a submodule at `web/icons` and serve the
  SVGs from there as `/<filename>.svg`.
- The authoritative consumer set is each consumer's `.gitmodules` (the
  submodule at `web/icons` pinning this repository); this repository does not
  enumerate its consumers.
- Commit changes here first, then advance each consumer's submodule pin to
  that commit. Bump pins deliberately, one app at a time.
- Adding or replacing an icon also requires updating the consumer's icon
  registry or URL helper where applicable.
