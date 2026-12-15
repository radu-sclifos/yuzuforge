<p align="center">
  <img src="docs/assets/yuzuforge.png" width="128" height="128" alt="An ivory keycap with a golden yuzu and a green leaf">
</p>

<h1 align="center">YuzuForge</h1>

<p align="center">
  An agent skill and Python CLI for designing and validating custom <a href="https://yuzukeycaps.com/playground">Yuzu Keycaps</a> sets.
</p>

I built YuzuForge for my Athena75. Every keycap set I found was *almost* right. There was always one little thing I'd change, so I decided to design my own.

It turns out I'm better at describing the keyboard I want than designing it by hand in the Yuzu Playground. With YuzuForge, I can describe a theme to an agent, import the JSON it generates, and tweak the details until the set feels right.

## Design your first set

Clone this repository, open its root in Codex, and try this prompt in a new session. The [skill](.agents/skills/yuzuforge/SKILL.md) runs locally with Python 3.9 or later.

> Use $yuzuforge to design a 75% ANSI set in navy and ivory with coral accents on Esc and Enter. Keep the existing legends, use Exact Fit, and validate the export.

The agent selects a layout, matches your colors to the bundled Yuzu catalog, and writes a recipe. The Python CLI applies the recipe and checks the resulting design for missing keys, layout changes, and potential readability issues.

You get two files. Here's how to try the included Laguna design.

1. **Import the design.** Open [`laguna.json`](examples/laguna.json) and load its contents through **Export/Import JSON** in the [Yuzu Playground](https://yuzukeycaps.com/playground). Check the layout and legends before ordering.
2. **Keep the recipe.** [`laguna.recipe.json`](examples/laguna.recipe.json) records the changes to the base design. Ask the agent to change just the Esc color and regenerate the set from the same base.

For another agent, copy the entire `yuzuforge` skill directory into its skills folder or point it to the included `SKILL.md`. Keep the scripts and assets together.

## Run locally

Use Python 3.9 or later from the repository root. No third-party packages are required.

```sh
python .agents/skills/yuzuforge/scripts/yuzu.py generate examples/laguna.recipe.json my-laguna.json
python .agents/skills/yuzuforge/scripts/yuzu.py validate my-laguna.json --same-layout .agents/skills/yuzuforge/assets/example.json
python -m unittest discover -s tests
```

Choose a new output filename on each run. Import the generated JSON in Playground under **Export/Import JSON**. Recipe files are inputs to YuzuForge only.

## Layouts and fit modes in v0.3.0

| Size | Layout | Exact Fit | Compatibility Kit |
| --- | --- | ---: | ---: |
| 60% | `ansi-60` | 61 | 73 |
| 65% | `ansi-65` | 68 | 82 |
| 75% | `ansi-75` | 81 | 96 |
| TKL | `ansi-tkl` | 87 | 99 |
| 96% | `ansi-96` | 100 | 114 |
| Full-size | `ansi-104` | 104 | 116 |
| Extended | `ansi-108` | 108 | 120 |

Exact Fit keeps only the selected board's keys. Compatibility Kit adds detached options such as alternate Shifts, Mac modifiers and row-specific navigation keys. The [universal kit](.agents/skills/yuzuforge/assets/layouts/universal-kit.json) is a separate 144-piece preset. See the [layout guide](.agents/skills/yuzuforge/layouts.md) for geometry, sizing, and limitations.

Use the same 75% recipe for both modes. Keep these options with the recipe when sharing the design.

```sh
python .agents/skills/yuzuforge/scripts/yuzu.py generate examples/laguna.recipe.json board.json --layout ansi-75 --mode exact-fit
python .agents/skills/yuzuforge/scripts/yuzu.py generate examples/laguna.recipe.json kit.json --layout ansi-75 --mode compatibility-kit
python .agents/skills/yuzuforge/scripts/yuzu.py validate kit.json --layout ansi-75 --mode compatibility-kit --strict
```

Try [Night Ferry 108](examples/night-ferry-108.json) directly in Playground or regenerate it from its [recipe](examples/night-ferry-108.recipe.json).

```sh
python .agents/skills/yuzuforge/scripts/yuzu.py generate examples/night-ferry-108.recipe.json my-ferry.json --layout ansi-108 --strict --min-contrast 4.5
python .agents/skills/yuzuforge/scripts/yuzu.py validate my-ferry.json --recolor-of .agents/skills/yuzuforge/assets/layouts/ansi-108.json --palette
```

The new presets and Night Ferry have been validated locally. Playground import remains unverified. Use either `--layout` or `--base`. Omitting both keeps the 81-key default. Maintainers can regenerate all eight preset files with `python tools/build_layouts.py`, which overwrites those preset files.

## Examples

- [Laguna](examples/laguna.json) changes colors and the Esc legend. See its [recipe](examples/laguna.recipe.json).
- [Lido 76](examples/lido-76.json) replaces the graphics with centered lettering and custom vector icons. See its [recipe](examples/lido-76.recipe.json) and the [design guide](.agents/skills/yuzuforge/design.md).

Validation uses a local catalog snapshot and checks layout consistency, references, and layer structure. Review font rendering, contrast, and print suitability in Playground before ordering.

## Art direction and validation in v0.2.0

Follow the [art direction guide](.agents/skills/yuzuforge/art-direction.md) to turn a theme into a palette and the [validation guide](.agents/skills/yuzuforge/validation.md) to interpret warnings. [After Rain](examples/after-rain.json) is a color-only example with a [reproducible recipe](examples/after-rain.recipe.json). It has been checked locally. Playground import is still unverified.

```sh
python .agents/skills/yuzuforge/scripts/yuzu.py swatches FCF8ED --on GN009 --min-contrast 4.5
python .agents/skills/yuzuforge/scripts/yuzu.py validate examples/after-rain.json --recolor-of .agents/skills/yuzuforge/assets/example.json --palette --min-contrast 4.5 --strict
```

By default, the CLI warns below 3:1 preview contrast and estimates layer fit and overlap on supported Cherry key tops. Use `--strict` to block output on warnings. The estimates cannot guarantee printed legibility.

## License

The original YuzuForge code and documentation are available under the [MIT License](LICENSE). Keep the copyright and license notice with copies or substantial portions of the software.

YuzuForge is an independent project. The MIT license does not grant rights to third-party catalog data, artwork, or trademarks included in or referenced by the assets and example designs. Check the applicable terms before redistributing those materials.
