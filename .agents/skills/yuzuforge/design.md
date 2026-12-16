# Redesigning a keycap set

Before designing or revising artwork, read the [artwork guide](artwork.md) and apply its final review.

Choose colors for backgrounds, text, modifiers, and accents. Pick a recurring motif. Try it on a 1u key, a dual legend, a wide modifier, and the spacebar. Keep key functions recognizable. Preserve symbol mappings and layer order unless the design calls for remapping.

## Replace legends in a recipe

Set `layers` in a key override to replace its entire layer list. An empty array creates a blank key. Combine it with `cap` if needed. The same override cannot also specify `legend` or `text`. New layers use their own colors after palette substitution.

This recipe replaces Esc with a sailboat and centers a lowercase q on the default layout.

```json
{
  "name": "Sail",
  "overrides": {
    "BGN001": {"cap":"RD004","layers":[
      {"id":"sail1","x":9.625,"y":-1.35,"lockX":"left","colorId":"GR002",
       "vectDef":"M3.3 0L3.3 4.7H0.2Z M3.9 1.4L6.6 4.7H3.9Z M0 5.3H6.8L5.5 6.6H1.3Z",
       "vectViewbox":"0 0 6.8 6.8","vectScale":35.696}
    ]},
    "BGN031": {"cap":"GR002","layers":[
      {"id":"letter1","x":9.625,"y":-1.65,"lockX":"left","colorId":"BL023",
       "textLabel":"q","textFontId":26,"textSize":6.6}
    ]}
  }
}
```

For repeated changes, generate overrides from the base programmatically. Assign unique layer IDs across the entire set. Use `labelId` to locate functions and read symbols from the original layers. Array positions do not determine IDs.

## Visual references

See `assets/lido-76.json` for examples rendered in Playground. BGN016 has two text layers, BGN057 combines an icon and a word, and BGN076 uses seven separate paths. These IDs belong to the bundled layout.

- With font 26 and `lockX` set to `left`, Lido uses an approximate horizontal center of `widthInKeyUnits * 19.05 / 2 + 0.1`. Centered text omits `alignX` and `textAlign`. Starting y values are -1.35 for modifiers, -1.65 for lowercase letters, and -4.55 and 1 for dual legends. Adjust these values for other designs.
- Put only path commands in `vectDef`. The exact field name is `vectViewbox`. It takes four numbers with positive width and height. Start from an example of similar scale. Inspect direction, fills, spacing, and margins visually.
- Check long labels on 1u keys, symbol pairs, homing keys, and spacebar icons. Validation covers structure and viewbox dimensions. It cannot measure actual glyph bounds or printed contrast. A successful import confirms the specific design tested.
