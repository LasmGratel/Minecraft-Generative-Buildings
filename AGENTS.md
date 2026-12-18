# Working on Generative Buildings

This repository builds walkable Minecraft Java structures from Python geometry and reference images. Use English for this file and follow the user's language for replies and visitor guides. The existing guides are in Simplified Chinese.

## Start with the requested site

- Read the site's guide and inspect its reference images before choosing scale, footprint, entrance direction, floor levels and materials. Preserve the original images.
- Keep edits within the requested project. Each site has its own engine, geometry and verifier. A change to one engine does not propagate to the others.
- For new sites, follow the layout in `Hangar/build/`. Keep the export entry point, geometry modules, renderer and verifier together. Put the finished NBT, guide and previews in the project directory.
- Use `Wolfsburg-Kanalwerk/` for the independent factory build. The earlier `generators/`, `mc_builder/` and `output/` tree is separate. Keep its implementation out of independent rebuilds.
- Respect site-specific constraints. The winter hangar keeps the central circle and entrance clear of aircraft and helicopters. North Anna's equipment is decorative. For Athens, preserve the correspondence between site numbers, map and visitor guide.

## Geometry and materials

- Target the user's large-structure NeoForge 1.21.1 setup. Deliver one gzip-compressed Java structure template per site with `DataVersion` 3955 unless the user requests another target. Use a lowercase, underscore-separated file stem.
- Coordinates and NBT dimensions use `(x, y, z)`. East is +X, up is +Y and south is +Z. NumPy grids use `grid[y, z, x]`. The two corners of `World.box` are inclusive. Walking targets specify the block under the player's feet.
- Keep `DIM`, verifier bounds, preview crops and placement instructions in sync. Use a fixed seed for procedural variation. Resolve paths from the script location for new tools.
- Use the project's `work/registry/` files to check block IDs and property values. Current namespaces are `minecraft`, `yuushya` and `rechiseled`. Local `icon-exports-x32/` images help select textures. Item icons alone do not establish that a block can be placed.
- Plan an accessible entrance, stairs, headroom, interior circulation and furnished rooms. Check that later passes preserve doorways, signs, equipment and lighting.
- Review the local exporter's air handling. In mask-based engines, `World.air` clears the design grid and `World.cut` marks volumes where empty cells must also be written into the NBT. Explicit air clears existing world blocks. Omitted cells preserve them.

## Build and verify

Run commands from the repository root with Python 3.12 and UTF-8 mode. The [README](README.md) lists dependencies, all entry points and rendering commands. Build only the affected site. Run its sibling `verify.py` after a successful export so it compares against the matching grid and palette. Keep Python assertions enabled.

For example, run these checks after changing the hangar.

```powershell
python -X utf8 Hangar/build/export.py
python -X utf8 Hangar/build/verify.py
python -X utf8 Hangar/build/work/audit.py
python -X utf8 Hangar/build/work/supports.py Hangar/build/work
```

- Inspect registry errors, read-back failures and any reported unsupported blocks. Test routes from the entrance to occupied spaces and upper floors. Check the support script's printed findings even when it exits successfully.
- Athens requires `--write` to produce the NBT. Include `--test` to check routes. The North Anna overview renderer also reads the Wolfsburg grid and rewrites both previews.
- For visual changes, inspect the resulting exterior and interior views. Update the site's guide and README entry when dimensions, dependencies, filenames or placement offsets change. Report any inferred details and distinguish offline checks from tests performed in Minecraft.

## Files to preserve

Keep finished `.nbt` files, previews, maps, guides, generator sources and compact block registries available to Git. Preserve `Wolfsburg-Kanalwerk/work/materials/icon_rgb.json`, which several renderers share, and the manually maintained `points.json` files in Wolfsburg and North Anna. Both `build/` and `work/` contain source files. Check `git status` and `git check-ignore -v` before changing ignore rules. Leave local Python packages, caches and generated grids out of commits.
