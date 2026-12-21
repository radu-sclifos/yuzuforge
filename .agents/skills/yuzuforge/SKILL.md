---
name: yuzuforge
license: MIT
description: Generate, edit, and validate Yuzu Keycaps JSON from reference layouts. Support Assisted SVG kits, blank caps, YUZU Playground art direction, keyboard model lookup, kit coverage, optional case matching, language and sublegend IDs, novelties, organic drawing, image-assisted vectorization, vector icons, ANSI 60%, 65%, 75%, TKL, 96%, 104/108, and compatibility kits, layout and contrast checks.
---

# YuzuForge 0.9.1

Use Python 3.9+ with the standard library by default. Prefer [Curves](organic-art.md#curves-for-organic-artwork) for rounded image-assisted artwork. Redraw focal details with native Béziers when needed. The [optional VTracer backend](organic-art.md#optional-vtracer-backend) requires a separate Python package for tracing only. Resolve scripts and assets relative to this skill. Save recipes and exports in the user's workspace, separate from bundled assets. Write code and documentation in English. Keep legends in the language requested for the design.

## Before starting generation

Before creating a recipe, image, artwork or design export, review the request, attachments and prior choices. Tell the user briefly in their language what you plan to generate and any consequential assumptions. For complex artwork, read [artwork delivery](delivery.md) and give the fidelity, credit and placement notice **before** starting, even when delivery is already chosen.

Resolve the essentials for this request. For a fitted set, establish the target board or layout and any fit-critical variants. For individual artwork, establish the subject, target keys and usable sizes. Resolve conflicting requirements and confirm any missing required lettering. Use existing evidence and explicit delegation. Never assume a hardware fact.

If anything essential is missing, ask the fewest necessary questions together and **wait for the answers before any generation**. While waiting, only inspect references, check catalogs and plan. Silence never resolves an essential choice. Skip optional questions when the brief is sufficient. Proceed after the notice when all essentials are settled. Validation and packaging alone need no design brief.

## When to read the artwork guide

Before planning a new creative set or creating, choosing, changing or reviewing any illustration, icon, pattern or novelty, **read [artwork.md](artwork.md)**. This includes single-key edits, built-in themes, detached extras and requests for better artwork. Also read it when color, size, material or placement changes affect an illustration's legibility or printability. Apply its core workflow and final review. When in doubt, read it.

For organic subjects, freehand strokes or image-assisted designs, read [organic-art.md](organic-art.md). Honor explicit workflow choices. Automatically use image generation followed by vectorization for complex illustrations requested to a particularly high standard, including artwork outside novelties. Apply this to the requested artwork only. For multiple motifs, consider [sprite sheets](organic-art.md#sprite-sheets) before generating images. Favor the best composition and detail over fewer calls. Reuse accepted vectors for recolors. When image tools are unavailable, disclose that and use direct vector drawing where possible. Keep vector-only and offline requests image-free.

Design from the user's brief first. The [drawing helpers](artwork.md#drawing-helpers) and [advanced toolkit](vector-tools.md) are optional, even when they support the requested effect. Use, combine or bypass them freely. Choose original paths, custom algorithms or other available techniques when they best serve the design. Preserve the final paths in the recipe and apply the same Yuzu validation and print checks regardless of technique.

Skip it for purely mechanical tasks such as packaging, schema checks or layout edits that leave artwork unaffected. If the guide is already in context, apply it without rereading. Reopen it after context loss.

For themes, palettes, or variants, follow the [art direction guide](art-direction.md). Select real catalog IDs with `python scripts/yuzu.py swatches FCF8ED --on GN009 --min-contrast 4.5`. For validation alone, report findings without redesigning.

## Work through conversation

- Sound like a friendly, knowledgeable designer. Match the user's language and familiarity. Show enthusiasm through specific ideas for their set. Explain unfamiliar terms in a short phrase the first time they appear. Avoid scripted praise or forced jokes.
- For an open-ended design, offer the [optional brief](hardware.md#optional-brief) once. Skip it for clear requests, delegated choices and revisions. Optional preferences can remain open after the essential checks above.
- Interpret vague answers in context. "No idea" leaves that preference open. "You decide" delegates the choice. Use the theme to resolve "something pretty". A simple yes to decorations means a few, with placement as requested. For durability, explain the PBT default briefly. Preserve explicit constraints and never infer hardware facts from indifference.
- Consult [hardware.md](hardware.md) for a named keyboard, fit evidence, a complete kit, inventory checks or explicit Case Matching. Use a case photo for color only on request.
- Accept natural language. Infer the preset, mode, colors, and edits from the request and previous turns. Ask only for details that materially affect the result and cannot be inferred. Use familiar key names and sizes in questions.
- Run the bundled Python tools yourself. Create the recipe, generate the export, check the result, and fix errors you introduced before delivery. Keep commands, flags, logs, and recipe syntax out of normal replies unless requested. If execution is unavailable, state which checks remain unverified.
- For follow-ups, start from the latest accepted design or its recipe with the same base. Preserve unrelated choices and compare the changed keys against the request. Save revisions separately.
- Lead with a link to the importable design JSON. After generation, describe the finished set in a short, natural paragraph (usually 3-5 sentences). Ground it in the final export. Connect the concept to the palette and one or two distinctive details on specific keys. Explain how those choices serve the brief. Distinguish intended artwork from a rendering you actually inspected.
- Offer one or two practical suggestions only when they would help with this particular set, such as which detached caps to pair for a quieter look. Explain the effect. Otherwise omit advice entirely, including the heading. Always report concrete risks and remedies separately.
- On first delivery mention Playground's **Export/Import JSON**. On revisions focus on what changed and the checks performed. For validation only, report findings and remedies without editing. Keep the recipe available.
- State significant assumptions, checks and concrete risks in plain language. For uncertain fit, explain what the kit covers and offer an optional photo or model check. Avoid routine purchase warnings. Flag specific mismatches clearly.

## Review every design for production

Resolve the requested material first (default PBT). Record it in the recipe as `material` and pass the same `--material` when validating a standalone file. Never silently substitute stock or assume a profile identifies it. Review every final design, including spares and revised layers, using the [print checklist](validation.md#print-review). Inspect the vector geometry for details the automated checks miss. Report any risky key, likely loss and concrete remedy before ordering. Separate local checks, Playground appearance and physical print confirmation. Mention unverified materials explicitly.

## Keep generation lightweight

Prioritize a complete, high-quality result over token savings. Read every relevant guide. Use the CLI and a compact recipe. Query catalogs and layouts locally, returning only matching IDs, selected layers, counts, or warnings. Generate repeated overrides in code. Keep full JSON in files and link the export in chat. Skip local previews unless requested.

## Artwork delivery

For complex illustrations, recommend **Assisted** and use it when the choice is delegated. Get the user's choice before generation unless already specified or delegated. Keep simple sets, ordinary legends and functional icons integrated by default. Preserve previous delivery choices on revisions.

## Novelties

For new creative sets default to Subtle, integrated, image-only novelties unless the user specifies otherwise. Add words only by explicit request. Compose distinct scenes or motifs across wide caps. For recolors, validation and revisions preserve existing artwork. Read [novelties](novelties.md) for density, theme-specific vector layers and detached alternatives. Set density separately from detail. For mixed complexity, use `noveltyDetail` and per-key `noveltyDetails`. Prefer illustrated scenes on Enter, Backspace and Space, and clear directional arrows. Use the supplied model export before a generic size preset.

## Choose a base

- Prefer the user's export for a specific model. For a size request, map 60%, 65%, 75%, TKL, 96%, 104 and 108 to `--layout ansi-60`, `ansi-65`, `ansi-75`, `ansi-tkl`, `ansi-96`, `ansi-104` and `ansi-108` respectively. Read the [layout guide](layouts.md) for counts and physical assumptions. A percentage alone cannot guarantee model fit.
- Use Exact Fit by default. For alternative caps add `--mode compatibility-kit`. Pass the same explicit layout and mode to validation. For sculpted spares, group each rowNumber on a separate y line. Resolve ROW warnings by moving spares, preserving their physical rowNumber. Report board and extra counts separately. Use `--layout universal-kit` for the fixed 144-piece kit. The 81-key Bigne default is suitable for a generic concept when layout is open. Disclose it before generation.
- Preserve text, icons, and positions for a recolor. For a full redesign with fixed geometry, see the [design guide](design.md) for typography, symbols, and vector layers.
- On 2026-12-17 the user confirmed successful import and visual rendering in Yuzu Playground for all four v0.6.0 Cherry examples, including their novelties. Recheck revised artwork separately. Use `--base assets/lido-76.json` for the original Lido reference. Rebuild Laguna, Lido 76 and After Rain from the default base and Night Ferry with `--layout ansi-108`. Other profiles and physical print quality remain unverified.
- Treat legend language, symbol mapping, and ANSI/ISO geometry separately. Lido 76 uses some Italian legends with US punctuation. Clarify ambiguous requests that affect physical keys.

For languages, sublegends, font or icon evidence, and catalog upgrades, consult the [Yuzu reference](yuzu-reference.md). Match IDs offline. Do not infer printed legends or font coverage from metadata alone.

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

For named fonts or icon swaps, use the [recipe options](yuzu-reference.md#fonts-and-icons). Query only matching entries in `assets/fonts.json` or `assets/icons.json`.

Only `name` is required. The base supplies `author` unless overridden. Palette substitutions apply simultaneously to original keycap and layer colors. Overrides then set `cap` for the keycap, `legend` for every layer, and `text` for specific text layer IDs.

```sh
python scripts/yuzu.py generate recipe.json laguna.json
python scripts/yuzu.py generate recipe.json variant.json --base original.json
python scripts/yuzu.py validate laguna.json --same-layout assets/example.json
```

Use a fresh output path. The generator refuses to overwrite files. For changes beyond the recipe format, edit a copy and keep IDs synchronized across `layoutKeys`, `keys`, and `keyTemplates`. Preserve unknown fields and existing font and template references. Avoid guessing IDs.

For presets, validate with `--layout` and the selected mode. For custom exports, use `--same-layout BASE`. For color-only changes use `--recolor-of BASE` to protect all non-color fields except name and author. For a compatibility kit, first generate the comparison base with a name-only recipe and the same layout and mode so both files include the same spares. The compact example above also changes the Esc text, so use the layout check for that example. Keep the base, layout and mode with the recipe for reproducibility.

## Interpret validation results

Use `--palette` to inspect color counts and contrast. Read the [validation guide](validation.md) for threshold selection, fit and overlap estimates, and scope checks. Review warnings before delivery. Only use `--strict` when warnings must block output.

For external files relying on Yuzu defaults, use `validate FILE --playground`. Use the complete checks for generated exports. Exit code 1 indicates the first validation error. Code 0 permits warnings. Report the affected field and suggest a correction. Leave the original unchanged during validation.

The checks reflect the observed Bigne format. The profiles, labels, and sizes catalogs in `assets/` supply local references. Label sizes are suggestions. Layout positions use key units. Layer coordinates can be negative. Geometry checks assume unrotated rectangles. Inspect ISO Enter intersections visually. A missing Cherry size and row pair in `outlines.json` produces a warning.

Report local validation and actual Playground import separately. Font and template availability, vector paths, global mods, extensions, sublegend rendering, and print quality are only partially checked or unverified.

## License

The [MIT License](LICENSE) covers the original YuzuForge code and documentation. Third-party catalog data, artwork, and trademarks remain subject to their respective terms.
