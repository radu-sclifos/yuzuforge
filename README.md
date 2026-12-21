<p align="center">
  <img src="docs/assets/yuzuforge.png" width="128" height="128" alt="An ivory keycap with a golden yuzu and a green leaf">
</p>

<h1 align="center">YuzuForge</h1>

<p align="center">
  Describe your keyboard in chat. Get a custom set to import into <a href="https://yuzukeycaps.com/playground">Yuzu Keycaps</a>.
</p>

I built YuzuForge for my Athena75. Every keycap set I found was *almost* right. There was always one little thing I'd change, so I decided to design my own.

It turns out I'm better at describing the keyboard I want than designing it by hand in the Yuzu Playground. With YuzuForge, I can describe a theme to an agent, import the JSON it generates, and tweak the details until the set feels right.

## Install YuzuForge

### Download the ZIP

1. Download **[yuzuforge.zip](https://github.com/radu-sclifos/yuzuforge/releases/latest/download/yuzuforge.zip)** from the [latest release](https://github.com/radu-sclifos/yuzuforge/releases/latest).
2. Extract the archive. For Codex, put the entire `yuzuforge/` folder in `.agents/skills/` at your project root. For other agents, use their skills directory.
3. Check that `.agents/skills/yuzuforge/SKILL.md` exists in your Codex project. Open the project and start a new chat with `$yuzuforge`.

The agent needs local file access and Python 3.9 or later. It runs the design tools for you.

### Other installation options

**Already cloned this repository?** Open the repository root in Codex and start a new chat. The [project skill](.agents/skills/yuzuforge/SKILL.md) is already included.

**Using Codex in another project?** With Node.js and npm installed, run the [skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) from that project's directory.

```sh
npx skills add radu-sclifos/yuzuforge --skill yuzuforge --agent codex
```

Add `--global` to make the skill available across projects.

## Design your first set in chat

Open this repository in Codex and start a new chat. Tell the agent what you want your keyboard to look like. A mood, a few colors, or a favorite set is enough to get started.

> **You** · Use $yuzuforge to design a 75% keyboard inspired by a lagoon at night. Give it dark keys with light blue lettering and make Esc stand out.
>
> **YuzuForge** · I used the 81-key ANSI layout with slate blue modifiers and a light blue Esc. [Download Laguna](examples/laguna.json) and open **Export/Import JSON** in the [Yuzu Playground](https://yuzukeycaps.com/playground).

Keep refining the design in the same conversation.

> **You** · I like the blue. Make Enter match Esc and leave everything else alone.

The agent handles color matching, file generation, and validation. It saves a recipe alongside the design so you can ask for another variation later. **Only the design JSON goes into Playground.** Check the fit and lettering there before ordering.

## Artwork delivery

Before generation, YuzuForge summarizes the plan and waits for missing essentials, such as the layout needed for a specific keyboard or the wording of a custom legend. For complex artwork, it explains fine-detail limitations, image generation credits and manual placement. It recommends **Assisted** and uses it when you leave the choice to the agent.

- **Assisted** gives you a JSON with selected caps blank and a ZIP with sized SVGs and a placement guide. For complex motifs the agent can generate a transparent PNG, trace it and prepare a single-color SVG for each ink. Upload each SVG in Playground, then set the color, size and position. [Yuzu image upload guide](https://fkcaps.notion.site/Custom-image-upload-e5e214dc80c047ada20d97d3418eb2de)
- **Integrated** gives you the finished artwork in the JSON.
- **Blank** leaves the selected caps empty for your own artwork.

You can use any of these choices for artwork on the board or on spare caps.

## How much artwork do you want?

> **You** · Give my 81-key board a mountain theme with Bold novelties. Use illustrations without words and put a sunrise on the spacebar.

[Alpenglow](examples/alpenglow.json) puts 18 illustrated caps on the 81-key board. The compass arrows, alpine ridges and trees are drawn directly in the design. Keep the [recipe](examples/alpenglow.recipe.json) for revisions.

Choose **None**, **Subtle**, **Balanced** or **Bold**. On this board that means 0, 4, 10 or 18 caps. You can also ask for an exact number or name specific keys. New creative designs start with Subtle artwork integrated into the layout. Illustrated keys are image-only unless you request lettering. Recolors keep existing artwork.

- **Integrated** puts the artwork on the keyboard.
- **Extras** leaves the keyboard intact and adds illustrated alternatives.
- **Both** puts the artwork on the keyboard and supplies the standard caps as extras.

## How detailed should the artwork be?

> **You** · Give my Athena75 a space theme with a medium number of illustrated keys. Put the most detail on Enter, Backspace and the spacebar.

[Orbita 80](examples/orbita-80.json) uses the [80-key Athena75 layout](examples/athena75.base.json). Ten integrated novelties include a lunar landing, a rocket and a planetary panorama. The [recipe](examples/orbita-80.recipe.json) keeps the arrow keys simple.

Ask for **Minimal** silhouettes, **Detailed** symbols, **Illustrated** scenes or **Experimental** wave patterns. You can mix treatments across keys without changing how many caps are decorated. The built-in themes are alpine and orbital. For a different theme, ask the agent to draw original vector artwork.

## What else can I ask?

- “Here's my Yuzu export. Keep the layout and icons, but give it a warmer palette.”
- “Add spare keys for my 75% board, including Mac modifiers. How many extra caps will I get?”
- “Check this design for hard-to-read legends and overlapping icons. Leave the file unchanged.”

If you know your exact keyboard layout, attach its Yuzu export. Two boards sold as 75% can have different Shift keys or bottom rows.

For more elaborate artwork, describe how the shapes should move or fit together. Your agent can use the [advanced vector toolkit](.agents/skills/yuzuforge/vector-tools.md) to taper a ribbon, repeat petals around a center or cut a crescent out of a disk.

> Draw a crescent moon on Enter with a trail of four stars curving toward the upper right. Keep the lettering on the other keys.

## Softer illustrations

> Draw a sleepy fox curled up across the spacebar. Give it a different pose on Enter. Use only hand-drawn vectors.

Ask for **direct vectors**, **image generation followed by vectorization**, or leave the choice to the agent. For highly polished, complex illustrations, automatic mode uses an available image generator and turns the artwork into printable vector shapes. This can consume additional image generation credits. Without image tools, the agent can draw directly with smooth curves and variable-width strokes. Integrated delivery includes all the artwork in the JSON.

Your agent can generate related illustrations together on a **sprite sheet** and extract them individually. A detailed scene can still get its own image. For a recolor, the agent can reuse the existing artwork without generating another image.

YuzuForge 0.9.1 adds [Curves](.agents/skills/yuzuforge/organic-art.md#curves-for-organic-artwork) for rounded artwork. It smooths both outer edges and interior details such as eyes and paws. Your agent can redraw focal details by hand and keep the rest of the set unchanged. Curves runs with standard Python. VTracer is available as an optional alternative.

## Starting from your keyboard

A single prompt is enough. If you want help choosing, ask for a short design brief and fill in only the parts you care about.

> Make a complete 65% compatibility kit in forest green. Surprise me with the artwork.

**Keyboard Intelligence** looks up names in the bundled catalog (665 entries). Most entries identify a keyboard family without specifying every key. The built-in Athena75 profile uses four navigation keys. The standard 75% layout uses five. Both kits cover these two arrangements, with the spare caps displayed separately. For a different model, your agent can check the kit against a Yuzu export and flag missing sizes, rows or quantities.

> Match my charcoal case and copper knob. Use copper on just a few keys.

**Case Matching** is optional. Ask for it with a photo, color description or hex value. Your agent can suggest a harmonious, contrasting, monochrome or complementary palette, or pick up a hardware accent. Photos and catalog colors give an estimate of the printed result.

## How many keycaps will I get?

| Size | Exact Fit | Compatibility Kit |
| --- | ---: | ---: |
| 60% | 61 | 73 |
| 65% | 68 | 82 |
| 75% | 81 | 98 |
| Athena75 | 80 | 98 |
| TKL | 87 | 99 |
| 96% | 100 | 114 |
| Full-size | 104 | 116 |
| Extended | 108 | 120 |

By default, **Exact Fit** includes only the keys in the selected layout. **Compatibility Kit** adds spare caps such as alternate Shifts, Mac modifiers and row-specific navigation keys. The [universal kit](.agents/skills/yuzuforge/assets/layouts/universal-kit.json) is a separate 144-piece preset. You can ask for either option in plain language.

## Sets to try in Playground

Import the design JSON in [Yuzu Playground](https://yuzukeycaps.com/playground). Each set uses Cherry profile, dye-sublimated PBT and a small number of integrated, image-only novelties. The recipe is for your agent.

| Design JSON | Keys | Artwork | Recipe |
| --- | ---: | --- | --- |
| [Laguna](examples/laguna.json) | 81 | A crescent moon, a darting fish and a sailboat passing lagoon markers | [Laguna recipe](examples/laguna.recipe.json) |
| [Lido 76](examples/lido-76.json) | 81 | Beach huts, sailboats and a setting sun, paired with lowercase Italian modifiers | [Lido recipe](examples/lido-76.recipe.json) |
| [After Rain](examples/after-rain.json) | 81 | A park bench under an umbrella and a raindrop framed by leafy branches | [After Rain recipe](examples/after-rain.recipe.json) |
| [Night Ferry](examples/night-ferry-108.json) | 108 | A lighthouse, a compass on Num Lock and a ferry crossing a moonlit harbor | [Night Ferry recipe](examples/night-ferry-108.recipe.json) |

YuzuForge checks layout geometry locally, estimates color contrast and legend placement, and flags potential printing issues. Review your design in [Yuzu Playground](https://yuzukeycaps.com/playground) before ordering. Printed colors and physical fit may vary.

## License

The original YuzuForge code and documentation are available under the [MIT License](LICENSE). Keep the copyright and license notice with copies or substantial portions of the software.

YuzuForge is an independent project. The MIT license does not grant rights to third-party catalog data, artwork, or trademarks included in or referenced by the assets and example designs. Check the applicable terms before redistributing those materials.
