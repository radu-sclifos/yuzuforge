# Project language

Write all code, identifiers, comments, diagnostics, documentation, guides, and agent instructions in English. Preserve source data, proper names, and keycap legends in the intended language of each design.

## YuzuForge workflow

When packaging, build a single `build/yuzuforge.zip` directly from `.agents/skills/yuzuforge/` with `yuzuforge/` as the archive root. Exclude Python caches. Verify the archive against the source before replacing the previous ZIP. Avoid versioned build directories and archives unless requested.

Read `.agents/skills/yuzuforge/SKILL.md` first. Run generation and validation for the user. Return the importable JSON path and a short validation summary. Skip local previews unless requested.

For font or icon research, check `build/research/v0.4.0/` before opening Playground. This optional local cache is ignored by Git. Query it with Python and print only matching metadata. Read `fonts.json` by name (picker IDs need export confirmation) and `icons.json` by collection and icon name. Copy only the selected vector into the design, preserving layer placement and checking scale. Never dump entire SVG catalogs into chat. If the cache is absent, use the bundled Yuzu reference.
