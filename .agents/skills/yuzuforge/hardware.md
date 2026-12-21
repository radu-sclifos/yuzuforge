# Keyboard Intelligence

## Optional brief

Offer the unanswered parts as an editable list in the user's language. Keep the four groups. Adapt the examples and add a one-line explanation just below unfamiliar terms for beginners. Accept any subset or a sentence. Leave optional preferences open. Follow the [pre-generation check](SKILL.md#before-starting-generation) for missing essentials.

**Keyboard**
- Brand and model, size, unusual keys (a photo works too)
- Layout (ANSI usually has a wide rectangular Enter, ISO a tall L-shaped Enter)
- Exact Fit or Compatibility Kit (installed keys only or extra alternatives)

**Art direction**
- Theme or inspiration, favorite colors, colors to avoid and style
- Illustration method (optional): automatic, direct vector drawing, or generate an image and convert it to printable shapes
- Optional Case Matching (coordinate with the keyboard body using a photo or color)

**Legends and material**
- Language and font for the letters and symbols on the keys
- Material (PBT is the default plastic for everyday use)

**Novelties**

These are decorative keys with symbols or illustrations.
- Amount and level of detail
- Installed in the design or supplied separately for swapping
- For complex artwork, choose Assisted (place the SVGs yourself), Integrated (finished JSON) or Blank (empty caps).

## Resolve the board

1. Use the user's confirmed geometry first. Validate their export and preserve it with `--base` and `--same-layout`. A confirmed export is a reusable profile for later requests. Keep personal files outside the skill.
2. For a named board run `python scripts/yuzu.py boards "Athena 75"`. Try the model without the vendor or finish if needed. Read the best few matches. A local profile provides coordinates. A catalog name, slug, form factor or split/ortho flag only helps identify candidates. Keep model suffixes and regional variants distinct. Never assign a model slug to guessed geometry.
3. For an exact model without a confirmed layout, compare its manual or official layout diagram with the user's photo or description when available. Cite any external evidence. Check ANSI/ISO, function groups, knobs, screens, gaps, each navigation key and sculpted row, both Shifts, bottom modifiers, spacebar, arrows and numpad widths. Count switches only. Split, ortholinear and 1800 boards need independent checks. Ask one targeted question if a critical detail remains unknown. Offer a provisional generic kit when useful and identify assumptions.
4. For a complete kit with spares for a size, go directly to that size's [Compatibility Kit](layouts.md). A complete set of just the installed keys means Exact Fit. Reserve Universal Kit for explicit broad coverage. A 65% compatibility request needs no model interview. For a custom board, compare the closest kit with the supplied export and flag any shortfall. Avoid blanket fit claims.

When the user wants reassurance about fit and knows only the size, favor a size-specific kit unless they requested installed keys only. Keep designing when a reasonable provisional layout exists. Explain the likely fit in terms of actual alternatives. For example, "I included both four-key and five-key navigation options. That should work well for a US 75% with either of those arrangements, assuming the Shift and spacebar sizes match. A photo from above would help confirm the remaining sizes." Adapt this to the evidence. Never invent probabilities. If a known detail conflicts, name the affected key and offer a remedy.

## Check the inventory

The reference Athena75 uses `--layout athena75` with Delete, PgUp, PgDn and End on R1, R1, R2 and R3. The generic `ansi-75` adds Home after F12 and uses R1, R2, R3 and R4 for the column. Each compatibility kit includes the other's navigation alternatives. Check the installed board separately from its spares.

```sh
python scripts/yuzu.py validate kit.json --layout ansi-75 --mode compatibility-kit --covers athena75 --strict
python scripts/yuzu.py validate kit.json --covers board.json
```

Use a board-only target. Coverage counts label IDs, sizes, profiles, sculpted rows and repeated caps regardless of position. Check visible legends and novelty substitutions manually. Coverage cannot verify switch placement, stems, stabilizers or actual hardware. Report missing caps and suggest a specific replacement or extra. Check geometry separately with the layout or base comparison. Keep any more detailed fit notes outside the import.

## Case Matching (opt-in)

Only match the enclosure when requested. A keyboard name or attached layout photo alone gives no color instruction. Preserve an explicit palette. Prefer a supplied hex value, then a reliable swatch. For photos, estimate from several midtone areas of the case away from LEDs, glare and shadows. Separate the case from knobs, plates and badges. Note uncertainty from lighting, anodizing or translucency. If only a description is available, state the assumed color.

```sh
python scripts/yuzu.py case 443D4D --style harmony
python scripts/yuzu.py case 443D4D --style accent --accent B66A40
```

Choose harmony by default, contrast for a light/dark separation, monochrome for tonal variations, complementary for an opposing hue or accent to echo a hardware detail. Neutrals have no true opposite. The helper uses cool accents for harmony and a warm fallback for complementary neutrals.

Use the returned catalog IDs as starting points in the recipe for alphas, modifiers and a limited accent. Assign ink separately for each cap group, including spares. Inspect real pairs with `--palette` and follow [art direction](art-direction.md) and [print review](validation.md#print-review). Describe the relationship to the case and any approximation. The helper never edits a design or adds case metadata to Playground JSON.
