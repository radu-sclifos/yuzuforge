# Design checks

Run commands relative to the installed skill directory. Use paths to the actual workspace files.

```sh
python scripts/yuzu.py validate design.json --palette --same-layout assets/example.json
python scripts/yuzu.py validate recolor.json --recolor-of assets/example.json --min-contrast 4.5 --strict
python scripts/yuzu.py generate recipe.json new.json --palette --strict
```

## Imported files and generated designs

Use `validate design.json --playground` for public-format files that rely on editor defaults. This is a local compatibility check. It never submits the design. Keep the default complete checks for generation and for complete reference exports.

- Both modes require a physical layout, a keys object, a known profile, dye sublimation, and the presence of name, author, keyboard and language. Both check [localization IDs](yuzu-reference.md) and explicit key designs.
- Playground mode accepts null name, author or keyboard, absent or null designUrl, omitted mods/extensions/global layers, omitted or empty keyTemplates, partial keys, and missing layer IDs or positions. It warns about ignored IDs, missing key designs and unavailable placement estimates. The palette report covers explicitly supplied designs only.
- Generation requires a complete base. For a partial input, preserve the original and obtain a fully populated export before promising an exact recolor of default artwork. Never silently replace absent keys with a different preset.
- The validation mode and `--strict` are independent. Treat unknown language IDs as snapshot mismatches and check for catalog updates before claiming that Yuzu rejects them.

## Acceptance criteria

- `--same-layout BASE` checks IDs, labels, sizes, rows, and positions. It permits graphic redesigns.
- `--recolor-of BASE` also compares profile, templates, unknown fields, layer order, text, icons, and positioning. It allows only keycap and layer color IDs, design name, and author to differ. Both comparisons ignore physical key list ordering. Use the actual source export. The Laguna example replaces the Esc legend with artwork, so it passes the layout check and intentionally fails the recolor check.
- `--palette` counts caps including blanks. It lists legend and background pairs from weakest to strongest with layer counts. A cap with several layers contributes several times.
- `--min-contrast` accepts 1 through 21. The default 3 is a project review threshold. Try 4.5 for small lettering. Ratios use linearized sRGB relative luminance from catalog hex values, with 0.05 added to each luminance before division. Comparisons use unrounded values. Identical IDs always warn. Each layer is compared with the cap beneath it, ignoring overlaid artwork.
- By default a valid design with warnings returns 0. `--strict` returns 1 for any warning and prevents generation from writing the file. Structural failures also return 1. CLI argument parsing errors return 2. Validation never rewrites the input.

## Interpret warnings

| Warning | Review | Possible adjustment |
| --- | --- | --- |
| ROW | Different sculpted profiles share the same starting y coordinate | Separate the display rows while preserving each physical rowNumber |
| CONTRAST | Text or icon may blend into the cap | Search swatches with the cap ID as background |
| FIT | Estimated bounds exceed the top or placement cannot be modeled | Shorten, reposition, or resize the layer |
| OVERLAP | Two estimated layer boxes intersect | Inspect both IDs and adjust spacing if unintended |
| Missing outline | Surface dimensions unavailable for this size and row | Check the profile and inspect in Playground |

Only the bundled Cherry top rectangles are modeled. Bounds use the left lock, horizontal alignment, and y offsets relative to the cap center. Text uses approximate character widths and line heights. The vector height estimate uses a percentage of one 19.05 mm unit. Simple absolute polygons can be split into subpaths. Other paths use the full viewbox. The check tolerates 0.4 mm of edge overrun and requires more than 0.35 mm of intersection on both axes to flag a collision. These are local noise tolerances, not manufacturing clearances.

Missing outlines skip fit and collision checks for that key. Unsupported anchors and rotations may prevent estimates. Rounded corners, ISO cutouts, homing features, exact glyph shapes, SVG syntax, and printed contrast need visual inspection. A clean report cannot establish physical compatibility or import success.


## Print review

[Yuzu describes dye-sublimation on PBT](https://yuzukeycaps.com/lang/uk). The default review assumes PBT and the supported export process is `dyesub`. Recipe `material` is review metadata only. The CLI flag overrides it. Standalone exports do not encode stock. For another material, report the mismatch and confirm the supplier's process, minimum positive stroke and negative gap before recommending production. Never claim the exported file selects that material.

- Review text size, contrast, fit, overlap, smallest strokes, gaps, disconnected pieces and reversed lettering on every cap. Include templates, secondary legends and loose alternatives. For a fine detail, estimate millimeters as path units times `0.1905 * vectScale / viewBoxHeight`. Compare with supplier limits when available.
- Internal screening flags text sizes below 2, vector frames below 1 mm, simple polygon components below 0.25 mm and nearly parallel edges below 0.25 mm apart over at least 0.5 mm. These are review triggers, not Yuzu specifications or guarantees. The edge check handles explicit absolute commands and up to 256 qualifying segments. Curves, relative paths, tapered strokes, glyph shapes, implicit commands, rotations and interactions across layers require separate review.
- If details could merge or disappear, identify the key and likely defect, then suggest thicker lines, larger openings, fewer details or higher contrast. Preserve the approved artwork unless asked to revise it. For unresolved risk recommend checking a physical proof. Use `--strict` to block output on warnings.
