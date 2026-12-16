# Novelties and custom artwork

A novelty is one decorated physical cap, even when it has several layers. For a new creative design choose Subtle and integrated unless directed otherwise. Recipes without any novelty options and explicit `"none"` add no artwork. Neither erases artwork in an imported design. Rebuild from the undecorated base when changing density.

| Board | Subtle | Balanced | Bold |
| --- | ---: | ---: | ---: |
| 60% | 3 | 7 | 13 |
| 65% | 3 | 8 | 15 |
| 75% | 4 | 10 | 18 |
| TKL | 4 | 10 | 19 |
| 96% | 5 | 12 | 22 |
| 104 or 108 | 5 | 13 | 23 |

Use a nonnegative integer for an exact quantity. Other counts use approximately 5%, 12%, or 22%. Preset kits count the main board only. For a custom base with loose extras, specify an exact count and explicit board IDs.

## Recipe

```json
{"name":"Summit","novelties":"balanced","noveltyMode":"both","noveltyKeys":["BGN001","BGN057"],"noveltyAccent":"YW001"}
```

- `integrated` (default) decorates the board. `extras` keeps the standard board and adds decorated copies. `both` decorates the board and adds standard copies. Alternatives retain their original sizes and profiles, grouped by sculpted row below existing keys. Both detached modes add one cap per selection.
- List priority IDs in `noveltyKeys`. The remaining slots favor Esc, Enter, Space, Backspace, directional and modifier keys. Pin every ID for precise placement. Check partial arrow groups for unusual counts.
- Artwork runs after palette, font and key overrides. Those edits define the standard version. Use `noveltyArt` to replace the entire decorated layer list by selected key ID. The generator assigns layer IDs. Keep cap colors in overrides. Automatic alpine artwork inherits legend colors unless `noveltyInk` is set. Low-contrast `noveltyAccent` falls back to the main ink.
- For other themes, draw original paths for each selected cap in `noveltyArt`. Avoid unrelated mountain imagery. Use a single strong silhouette on Esc, recognizable directional motifs on arrows, image-only modifiers and distinct horizontal scenes on wide keys. Vary silhouettes and spacing instead of repeating a single icon. Include text only when explicitly requested, using custom text layers in `noveltyArt`. Keep line weights consistent and separate differently colored layers. See [layer recipes](design.md). For example:

```json
{"name":"Beacon","novelties":1,"noveltyKeys":["BGN001"],"noveltyArt":{"BGN001":[{"x":9.625,"y":-1.35,"lockX":"left","colorId":"GR001","vectScale":32,"vectViewbox":"0 0 10 10","vectDef":"M5 0L6 4L10 5L6 6L5 10L4 6L0 5L4 4Z"}]}}
```

## Verification

Run the standard validator. For integrated sets also compare the source layout. Detached sets intentionally differ in size. Compare against a reference generated with identical base, kit mode, novelty count, targets and delivery mode. Verify the board IDs and positions separately, count spares, and review contrast, fit, overlap and mixed-row warnings. Report board count, novelty count and added caps separately. Actual path rendering requires Playground.


## Compose for the physical cap

- Treat a wide cap as one composition. Connect foreground and background with a shared contour, movement or negative space. Give it a focal point instead of placing unrelated stock symbols side by side. Vary the scene across Enter, Backspace, Shift and Space.
- A cable car crossing a gorge illustrates the principle: the cable leads the eye, the cabin anchors the scene and the windows expose the keycap color. Adapt the idea to the theme rather than reusing the subject. Judge the silhouette at physical size before adding detail.
- Preserve the last accepted design. For single-key feedback, compare every unrelated cap and its geometry to the prior export. Keep the chosen delivery mode. A confirmed model-specific layout takes precedence over a generic percentage. Align navigation keys by both position and sculpted row.
- A successful Playground rendering only confirms on-screen appearance. Review narrow cables, fine tips, tiny windows and cutouts using the [print checklist](validation.md#print-review).
