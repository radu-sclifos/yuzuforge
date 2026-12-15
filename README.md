# YuzuForge

Create and validate custom [Yuzu Keycaps](https://yuzukeycaps.com/playground) designs with an agent or a Python CLI. The skill includes an 81-key Cherry ANSI layout, color and size catalogs, and two example designs tested in Playground.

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
