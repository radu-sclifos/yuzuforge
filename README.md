<p align="center">
  <img src="docs/assets/yuzuforge.png" width="128" height="128" alt="An ivory keycap with a golden yuzu and a green leaf">
</p>

<h1 align="center">YuzuForge</h1>

<p align="center">
  Describe your keyboard in chat. Get a custom set to import into <a href="https://yuzukeycaps.com/playground">Yuzu Keycaps</a>.
</p>

I built YuzuForge for my Athena75. Every keycap set I found was *almost* right. There was always one little thing I'd change, so I decided to design my own.

It turns out I'm better at describing the keyboard I want than designing it by hand in the Yuzu Playground. With YuzuForge, I can describe a theme to an agent, import the JSON it generates, and tweak the details until the set feels right.

## Design your first set in chat

Open this repository in Codex and start a new chat. Tell the agent what you want your keyboard to look like. A mood, a few colors, or a favorite set is enough to get started.

> **You** · Use $yuzuforge to design a 75% keyboard inspired by a lagoon at night. Give it dark keys with light blue lettering and make Esc stand out.
>
> **YuzuForge** · I used the 81-key ANSI layout with slate blue modifiers and a light blue Esc. [Download Laguna](examples/laguna.json) and open **Export/Import JSON** in the [Yuzu Playground](https://yuzukeycaps.com/playground).

Keep refining the design in the same conversation.

> **You** · I like the blue. Make Enter match Esc and leave everything else alone.

The agent handles color matching, file generation, and validation. It saves a recipe alongside the design so you can ask for another variation later. **Only the design JSON goes into Playground.** Check the fit and lettering there before ordering.

## How much artwork do you want?

> **You** · Give my Athena75 a mountain theme with Bold novelties. Use illustrations without words and put a sunrise on the spacebar.

[Alpenglow](examples/alpenglow.json) puts 18 illustrated caps on the 81-key board. The compass arrows, alpine ridges and trees are drawn directly in the design. Keep the [recipe](examples/alpenglow.recipe.json) for revisions.

Choose **None**, **Subtle**, **Balanced** or **Bold**. On this board that means 0, 4, 10 or 18 caps. You can also ask for an exact number or name specific keys. New creative designs start with Subtle artwork integrated into the layout. Illustrated keys are image-only unless you request lettering. Recolors keep existing artwork.

- **Integrated** puts the artwork on the keyboard.
- **Extras** leaves the keyboard intact and adds illustrated alternatives.
- **Both** puts the artwork on the keyboard and supplies the standard caps as extras.

## What else can I ask?

- “Here's my Yuzu export. Keep the layout and icons, but give it a warmer palette.”
- “Add spare keys for my 75% board, including Mac modifiers. How many extra caps will I get?”
- “Check this design for hard-to-read legends and overlapping icons. Leave the file unchanged.”

If you know your exact keyboard layout, attach its Yuzu export. Two boards sold as 75% can have different Shift keys or bottom rows.

## Agent setup

Codex can use the [project skill](.agents/skills/yuzuforge/SKILL.md) when you open the repository root. For another compatible agent, copy the entire `.agents/skills/yuzuforge` folder into its skills directory or point it to the included `SKILL.md`.

The agent needs local file access and Python 3.9 or later to run the bundled tools. No extra packages or manual terminal commands are needed.

## How many keycaps will I get?

| Size | Exact Fit | Compatibility Kit |
| --- | ---: | ---: |
| 60% | 61 | 73 |
| 65% | 68 | 82 |
| 75% | 81 | 96 |
| TKL | 87 | 99 |
| 96% | 100 | 114 |
| Full-size | 104 | 116 |
| Extended | 108 | 120 |

By default, **Exact Fit** includes only the keys in the selected layout. **Compatibility Kit** adds spare caps such as alternate Shifts, Mac modifiers and row-specific navigation keys. The [universal kit](.agents/skills/yuzuforge/assets/layouts/universal-kit.json) is a separate 144-piece preset. You can ask for either option in plain language.

## Sets to try in Playground

- [Laguna](examples/laguna.json) pairs light blue legends with a dark 75% layout.
- [Lido 76](examples/lido-76.json) features lowercase letters, sailboats, and a sunset on the spacebar.
- [After Rain](examples/after-rain.json) uses sage, deep teal, and amber accents.
- [Night Ferry](examples/night-ferry-108.json) adds a dedicated numpad and four macro keys to a navy and ivory design.

Laguna and Lido 76 have been imported into Playground. After Rain and Night Ferry have passed local validation. The agent estimates contrast and spacing from the bundled catalogs. Actual print colors and fit can vary.

## License

The original YuzuForge code and documentation are available under the [MIT License](LICENSE). Keep the copyright and license notice with copies or substantial portions of the software.

YuzuForge is an independent project. The MIT license does not grant rights to third-party catalog data, artwork, or trademarks included in or referenced by the assets and example designs. Check the applicable terms before redistributing those materials.
