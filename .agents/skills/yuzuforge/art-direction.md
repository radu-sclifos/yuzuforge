# Art direction

Before designing or revising artwork, read the [artwork guide](artwork.md) and apply its final review.

## Translate a brief into a design

Write a short working brief before choosing IDs. Identify the subject, lighting, and one recognizable detail. Record what must stay fixed, including layout, language, specific keys, required colors, and whether legends may change. For an open brief, choose a direction and state the assumption. Avoid adding symbols, translations, or graphics to a color-only request.

For example, a reading room after rain suggests muted foliage through glass, dark window frames, and two warm reading lamps. In **After Rain**, sage covers the typing field, deep teal connects the perimeter, and amber marks Esc and Enter. Light legends on teal keep the narrow navigation column readable.

## Match the drawing style to the subject

For organic briefs, favor expressive silhouettes, natural weight shifts, flowing contours and purposeful variation in line thickness. Follow [organic artwork guidance](organic-art.md). For precise graphic briefs, preserve hard edges, repetition and symmetry when they serve the idea. Choose the technique independently of novelty count and keep the agent free to invent new approaches.

## Compose by function

1. Map physical keys from the actual layout. Group related functions before assigning colors. Use the existing symbol pairs, distinguish left and right modifiers, and check homing keys. Decide whether the number row belongs to the typing field or forms a separate band.
2. Establish the largest field first. Add one supporting block for structure. Choose a focal point by function or physical position. Test the board at a distance. If every cluster competes for attention, remove an accent or repeat a quieter background.
3. For gradients, interpolate by physical key centers, including wide keys and gaps. After matching catalog colors, check for abrupt jumps and repeated bands. Keep legends readable at both ends and through the middle.
4. For multiple concepts, vary the balance of light and dark, position of accents, grouping, or typography within the brief. Explain what changes between variants. Keep any explicitly requested constants fixed.

## Choose catalog colors

Start from an approximate hex target. For a legend, filter candidates against the actual keycap ID. These commands find a sage keycap and warm white lettering on teal.

```sh
python scripts/yuzu.py swatches C5C9B6
python scripts/yuzu.py swatches FCF8ED --on GN009 --min-contrast 4.5
```

The first five candidates are ranked by Euclidean distance in 8-bit RGB. Zero means the catalog hex matches exactly. Compare adjacent candidates by eye, especially for saturated or subtle tones. Report the selected IDs and any important approximation. The preview does not predict printed color.

| After Rain role | Cap | Legend | Keys | Preview ratio |
| --- | --- | --- | ---: | ---: |
| Typing field | GN002 | GR001 | 47 | 9.01 |
| Perimeter and space | GN009 | GR002 where present | 32 | 6.02 |
| Esc and Enter | YW021 | GR001 | 2 | 9.08 |

The base uses OG024 for legends on both letter keys and modifiers. Replacing it globally with charcoal leaves charcoal on teal. Apply a legend override to each marked teal key, including icons. For a pure recolor leave the spacebar blank and use `--recolor-of`. The illustrated example adds a pale gold drop (YW015, 5.20:1 on GN009) between light branches. Inspect the final pairs with `--palette` and use `--same-layout` for artwork changes.

## Give legends a hierarchy

For redesigns, establish the main alphabet, modifiers, and secondary symbols as separate roles. Use one consistent anchor and casing per role. Prefer a shorter familiar label over shrinking a single long word. Keep paired symbols in a predictable order. Verify any requested script with an actual font sample before promising coverage. See [layer recipes](design.md) for coordinates and scale.

Develop a motif from one detail. Simplify it into a silhouette that survives on a 1u cap, then echo it on a wider key. Reserve the most complex composition for a large surface. Check that arrow direction, modifier identity, and homing marks remain clear. Avoid relying on color alone for unfamiliar functions.

## Review and deliver

Inspect one representative of each role, then the longest text, smallest symbol, widest key, and weakest contrast pair. Review each reported overlap in context. Preserve intentional effects and explain them. When possible, fix readability by changing a legend before disturbing the whole palette. Revalidate after edits.

Deliver the importable design, reproducible recipe, a concise rationale and the actual check results. State which effects still need Playground or physical inspection. For validation-only requests, report findings without redesigning the set.
