# Icons

Shared SVG assets used by Plogger, Dossier, Ampy3, and mcp-gateway (each as the `web/icons` Git submodule).

## Layout

All SVGs live in the repository root with globally unique filenames. There are no
app-specific or category subdirectories.

```text
Icons/
  *.svg
  README.md
  LICENSE
```

Because the assets are served from the repository root by both consumers, a new
icon must not reuse an existing filename. For shared brands, keep one canonical
file and point every consumer at it. If genuinely different artwork must
coexist, prefix the collision (for example, `service-github.svg`) and explain
the reason in the commit message.

## Consumers

Both apps add this repository as a submodule at `web/icons` and pin the same
commit:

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

1. Adding a uniquely named SVG here.
2. Updating the consumer's icon registry or URL helper where applicable.
3. Including provenance in the commit message for third-party artwork.
4. Committing this repo first, then advancing both submodule pins to that commit.
