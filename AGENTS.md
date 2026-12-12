# AGENTS.md

## Purpose

This repository is the shared SVG icon set consumed by four apps: `ampy3`,
`dossier`, `mcp-gateway`, and `plogger`. Each app adds this repository as a
submodule at `web/icons`, so every file here is part of those apps' asset
surface: renames, removals, and artwork changes can break consumers.

## Repository layout

- All SVGs live at the repository root. There are no app-specific or category
  subdirectories.
- `README.md`, `LICENSE`, and `.gitattributes` sit at the root alongside the
  SVGs.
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
  `openai`/`openai-light`. Update the pair together when a brand changes.
- Names in use cover brands (`aws`, `docker`, `github`), roles and concepts
  (`agent`, `audit`, `cache`, `database`, `server`, `tool`), and app marks
  (`logo.svg`, `logo-mark.svg`, `favicon.svg`).
- Include provenance in the commit message for third-party artwork.

## Verification

There is no build step. CI (`.github/workflows/ci.yml`) runs on pushes and pull
requests and fails when:

- a tracked `*.svg` is not well-formed XML;
- a filename does not match `^[a-z0-9]+(-[a-z0-9]+)*\.svg$`;
- two tracked filenames collide case-insensitively.

The check uses only the Python standard library, so the same block can be run
locally from the repository root with `python3` (as in CI) or `python`
(Windows).

## Consumption

- Consumers pin this repository as a submodule at `web/icons` and serve the
  SVGs from there as `/<filename>.svg`.
- Treat the README's consumer list as dated: the authoritative consumer set is
  the four apps' `.gitmodules` (`ampy3`, `dossier`, `mcp-gateway`, `plogger`).
- Commit changes here first, then advance each consumer's submodule pin to
  that commit. Bump pins deliberately, one app at a time.
- Adding or replacing an icon also requires updating the consumer's icon
  registry or URL helper where applicable.
