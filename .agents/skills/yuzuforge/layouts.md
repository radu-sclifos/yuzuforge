# ANSI presets and fit modes

These generic Cherry dye-sub presets use US ANSI geometry. Sizes describe one specific arrangement per format. Check a model's right Shift, bottom row, navigation column, knob cutouts, and numpad against the user's keyboard before claiming a fit. The original 81-key geometry has been seen in Playground. The new presets and extra rows have only been checked locally.

| Format | CLI preset | Exact Fit | Compatibility Kit | Physical details |
| --- | --- | ---: | ---: | --- |
| 60% | [ansi-60](assets/layouts/ansi-60.json) | 61 | 73 | 15u, Esc in the top left, Fn, no dedicated arrows |
| 65% | [ansi-65](assets/layouts/ansi-65.json) | 68 | 82 | 16u, arrows and a Delete, PgUp, PgDn, End column |
| 75% | [ansi-75](assets/layouts/ansi-75.json) | 81 | 98 | Original Bigne geometry, right Shift 1.75u, right Alt and Fn 1.25u |
| Athena75 | `athena75` | 80 | 98 | Four aligned navigation keys starting with Delete beside the function row |
| TKL | [ansi-tkl](assets/layouts/ansi-tkl.json) | 87 | 99 | Standard separated navigation and arrow clusters, no number pad |
| 96% | [ansi-96](assets/layouts/ansi-96.json) | 100 | 114 | 19u, compact top row, dedicated arrows, 1u numpad zero |
| Full-size | [ansi-104](assets/layouts/ansi-104.json) | 104 | 116 | TKL plus a 17-key numpad with 2u zero |
| Extended | [ansi-108](assets/layouts/ansi-108.json) | 108 | 120 | ANSI 104 plus M1 through M4 above the numpad |

See [hardware.md](hardware.md) for model lookup, the Athena75 variant and kit coverage.

## Choose the scope

- **Exact Fit** is the default for a board. It keeps exactly the selected keys. Use an actual export via `--base` for model-specific geometry. For a supplied file all caps in it are preserved, including any existing extras.
- **Compatibility Kit** adds selected alternatives below the board. State the board count and the extra count before ordering. Extras include two Cmd and two Opt keycaps at 1.25u, alternative modifier widths, a different right Shift and, where applicable, different sculpted navigation rows or numpad keys. See [the cap lists](scripts/compatibility.py) for exact quantities. This mode requires a built-in board. Without a layout it uses the 75% board. It cannot infer spares for an arbitrary export.
- [Universal Kit](assets/layouts/universal-kit.json) is a separate fixed 144-piece assortment. Use `--layout universal-kit` by itself. Compatibility mode keeps all 144 pieces. For the board without the 36 extras, select `ansi-108`.

## Generate and verify

Save a recipe such as `{"name":"Studio"}`. Keep the layout and mode with the recipe instructions. The same recipe works across the two modes of a preset when it only addresses board keys. A palette substitution also applies to the spare caps. Individual overrides only affect their target IDs. Inspect and style any remaining extras for a cohesive set.

```sh
python scripts/yuzu.py generate recipe.json board.json --layout ansi-75 --mode exact-fit
python scripts/yuzu.py generate recipe.json kit.json --layout ansi-75 --mode compatibility-kit
python scripts/yuzu.py validate kit.json --layout ansi-75 --mode compatibility-kit --strict
```

Validation compares IDs, label IDs, sizes, rows, and coordinates with the selected preset. Use `--same-layout` with a supplied export for independent layouts. Keep the preset and mode outside the import JSON. Without either option, generation preserves the original 81-key Bigne default.

The 75% uses BGN IDs and the original Bigne colors. The 60%, 65%, and 96% use C60, C65, and C96 prefixes. TKL keeps ANSI 104 IDs with gaps where the numpad was removed. The two full-size boards and universal kit share YF001 through YF104. Detached compatibility extras use SP IDs within the selected preset. Find keys by size, label, and position before reusing a recipe. The neutral presets use GR001 and GR002 in both directions for caps and legends.

## Full-size and universal kit details

The main block spans 15u. It has a horizontal 2.25u Enter, 2.25u and 2.75u Shifts, a 6.25u spacebar, and seven 1.25u bottom modifiers. F, J, and numpad 5 have homing bars. The numpad uses a horizontal 2u zero and vertical 2u plus and Enter. Macro labels describe printed keycaps only. Key functions depend on the keyboard.

## Universal kit extras

| IDs | Alternatives |
| --- | --- |
| YF109–YF115 | ISO Enter, ISO hash, stepped Caps Lock, row 3 Page Down, 1.25u Shift, ISO backslash and AltGr |
| YF116–YF124 | 1.75u, 2u and 1u Shifts, F13, row 1 Delete and Home, row 4 End, 1u numpad zero and plus |
| YF125–YF133 | Two Cmd and two Opt caps at 1.25u, 1.25u Fn, and 1u Ctrl, Alt, Win and Fn |
| YF134–YF138 | Two 1.5u Ctrl and two 1.5u Alt caps with another 1u Win for a 7u bottom row |
| YF139–YF144 | Blank spacebars of 7u, 6u, 2.25u, 2.75u, 1u and 2u |

Spare caps are grouped by sculpted row on separate display lines. Preserve each rowNumber when moving alternatives. Matching every cap to one profile would change the physical kit. Each key retains its own sculpted row. The ISO alternatives provide physical options only. For localized symbols or a particular board, confirm the language, key widths, row profiles and stabilizer positions. The kit includes all 144 pieces in the export. Remove unwanted extras from all three key maps before ordering a smaller set.
