# Yuzu reference and catalog maintenance

Use the bundled snapshot offline for normal requests. Consult this guide when handling localization, diagnosing imports, or updating the skill. Last checked on 2026-12-15.

## Language and legends

- [Language IDs](assets/languages.json) include language variants and layouts. English ANSI defaults to JSON `null`. Italian is `"italian"`, not `"it"`. Language does not determine physical ANSI or ISO geometry.
- [Secondary alphabets](assets/sublegends.json) are transcribed from the [JSON guide](https://yuzukeycaps.com/dev/json). An empty list clears the global selection. A Japanese secondary legend uses `hiragana` or `katakana` in global `layers`. Neither is a primary language ID.
- Optional recipe fields `language` and `sublegends` set export fields `language` and `layers` respectively. Omitted fields inherit the base. For example, `{"name":"Kana","language":null,"sublegends":["hiragana"]}` requests a secondary alphabet. It preserves explicit per-key artwork.
- Changing metadata alone does not establish that the expected symbols render. For a localized design, prefer a matching export. Compare the actual label IDs and printed text, including shifted symbols. The label catalog supplies defaults but no complete position map. State what remains unverified. For a typography-only change, keep both language fields unchanged.

## Import and design evidence

The [JSON guide](https://yuzukeycaps.com/dev/json) and [type definitions](https://yuzukeycaps.com/dev/ts) describe the public file format. Use [import checks](validation.md) for files relying on defaults. A file can omit individual designs and leave `keyTemplates` empty. Yuzu resolves the missing designs on import. Do not assign arbitrary template IDs.

The official example uses font ID 25. Bigne, Laguna, and Lido 76 use 26. Neither observation establishes a family name or script coverage. Retain the source ID unless an export establishes a replacement. No public font catalog was listed at review time.

[Legend symbols](https://yuzukeycaps.com/dev/symbols) are text. The four arrow entries in the label snapshot have empty content. Use real vector data from exports or original paths for icons. Store path data in `vectDef` and the viewbox in `vectViewbox`. Keep the order of per-key layers, which print bottom first.

## Refreshing the snapshot

The [Configuration API](https://yuzukeycaps.com/dev/api) lists public, read-only GET endpoints. The [Playground API](https://yuzukeycaps.com/dev/playground) is a separate interface for opening a design. Catalog updates require no uploads or account credentials.

| Endpoint | Local asset or purpose |
| --- | --- |
| [Languages](https://yuzukeycaps.com/api/dev/languages) | languages.json |
| [Labels](https://yuzukeycaps.com/api/dev/labels) | labels.json |
| [Profiles](https://yuzukeycaps.com/api/dev/profiles) | profiles.json |
| [Sizes](https://yuzukeycaps.com/api/dev/sizes) | sizes.json |
| [Cherry outlines](https://yuzukeycaps.com/api/dev/outlines?profile=cherry) | outlines.json, scoped to Cherry |
| [Colors](https://yuzukeycaps.com/api/dev/colors) | colors.json |
| [Layouts](https://yuzukeycaps.com/api/dev/layouts) | layouts.json, an index without key coordinates |
| [Creations](https://yuzukeycaps.com/api/dev/creations) | creations.json, design summaries |

1. Check the current portal for contract changes and any new font, icon, or template resources. Fetch only documented endpoints into an ignored staging directory under `build/`. Keep the existing snapshot intact on network or JSON failures.
2. Reject error objects even on HTTP success. Expect an object for sizes and arrays for the other listed resources. Compare field types and IDs, inspect removals and changed meanings, and review sublegend IDs separately in the JSON guide.
3. Keep profile-specific outlines separate. Preserve authored presets in `assets/layouts/`. Confirm redistribution terms before bundling new third-party materials.
4. Run the tests, regenerate example designs in a temporary directory, and check layouts and warnings. Verify changed rendering assumptions in Playground before recording them as confirmed.
