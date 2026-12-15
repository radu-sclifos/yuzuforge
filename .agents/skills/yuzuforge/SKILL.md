---
name: yuzuforge
license: MIT
description: Generate, edit, and validate Yuzu Keycaps JSON from reference layouts. Use for YUZU Playground art direction, color matching, legends, vector icons, layout and contrast checks.
---

# YuzuForge

Use Python 3.9+ with the standard library. Resolve scripts and assets relative to this skill. Save recipes and exports in the user's workspace, separate from bundled assets. Write code and documentation in English. Keep legends in the language requested for the design.

For themes, palettes, or variants, follow the [art direction guide](art-direction.md). Select real catalog IDs with `python scripts/yuzu.py swatches FCF8ED --on GN009 --min-contrast 4.5`. For validation alone, skip design work.

## Choose a base

- Prefer the user's export. If no keyboard is specified, disclose the default choice of `assets/example.json` (Bigne, 81 keys, ANSI, Cherry, dye sublimation). A different keyboard requires key positions. The layouts catalog lists names and slugs, and the creations catalog contains metadata.
- Preserve text, icons, and positions for a recolor. For a full redesign with fixed geometry, see the [design guide](design.md) for typography, symbols, and vector layers.
- Screenshots confirm that Laguna and Lido 76 rendered in Playground on the same 81-key Cherry layout with font 26. Use `--base assets/lido-76.json` for the second model. Other profiles and physical print quality remain unverified.
- Treat legend language, symbol mapping, and ANSI/ISO geometry separately. Lido 76 uses some Italian legends with US punctuation. Clarify ambiguous requests that affect physical keys.

## Generate a set

Find IDs in `layoutKeys`. Use positions to distinguish repeated keys such as Shift and Alt. Inspect `keys[id].layers` for text and icons. Select IDs from `assets/colors.json`, treat hex values as previews, disclose approximations, and check legibility.

Save a JSON recipe for each variant. This example replaces orange legends with light blue and customizes Esc.

```json
{
  "name": "Laguna",
  "palette": {"OG024": "BL013"},
  "overrides": {"BGN001": {"cap": "BL013", "legend": "GR001", "text": {"L001": "ESC"}}}
}
```

Only `name` is required. The base supplies `author` unless overridden. Palette substitutions apply simultaneously to original keycap and layer colors. Overrides then set `cap` for the keycap, `legend` for every layer, and `text` for specific text layer IDs.

```sh
python scripts/yuzu.py generate recipe.json laguna.json
python scripts/yuzu.py generate recipe.json variant.json --base original.json
python scripts/yuzu.py validate laguna.json --same-layout assets/example.json
```

Use a fresh output path. The generator refuses to overwrite files. For changes beyond the recipe format, edit a copy and keep IDs synchronized across `layoutKeys`, `keys`, and `keyTemplates`. Preserve unknown fields and existing font and template references. Avoid guessing IDs.

Compare the result with the base. For fixed layouts, pass the actual base to `--same-layout` to check IDs, labels, sizes, rows, and coordinates regardless of array order. For color-only requests use `--recolor-of BASE` to protect all non-color fields except name and author. Laguna also changes the Esc text, so use the layout check for that example. Deliver the complete importable JSON and identify the recipe separately for reproducibility.

## Interpret validation results

Use `--palette` to inspect color counts and contrast. Read the [validation guide](validation.md) for threshold selection, fit and overlap estimates, and scope checks. Review warnings before delivery. Only use `--strict` when warnings must block output.

Run `validate` without `--same-layout` for standalone checks. Exit code 1 indicates the first validation error. Code 0 permits warnings. Report the affected field and suggest a correction. Leave the original unchanged during validation.

The checks reflect the observed Bigne format. The profiles, labels, and sizes catalogs in `assets/` supply local references. Label sizes are suggestions. Layout positions use key units. Layer coordinates can be negative. Geometry checks assume unrotated rectangles. Inspect ISO Enter intersections visually. A missing Cherry size and row pair in `outlines.json` produces a warning.

Report local validation and actual Playground import separately. Font and template availability, vector paths, global mods, extensions, layers, and print quality are only partially checked or unverified.

## License

The [MIT License](LICENSE) covers the original YuzuForge code and documentation. Third-party catalog data, artwork, and trademarks remain subject to their respective terms.
