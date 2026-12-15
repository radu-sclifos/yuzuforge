# YuzuForge

Create and validate custom [Yuzu Keycaps](https://yuzukeycaps.com/playground) designs with an agent or a Python CLI. The skill includes seven Cherry ANSI board presets, a 144-piece kit, color and size catalogs, and two example designs tested in Playground.

## Use with Codex

Clone this repository and open its root in Codex. The local skill lives in [`.agents/skills/yuzuforge`](.agents/skills/yuzuforge/SKILL.md). Try this prompt in a new session.

> Use $yuzuforge to create a navy and ivory set with coral accents. Keep the 81-key layout and validate the export.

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
