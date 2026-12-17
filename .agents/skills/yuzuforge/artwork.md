# Artwork for physical keycaps

Read the core workflow and final review for every artwork task. Use the technique sections that fit the brief. If a design is weak, revise the composition before polishing details. A clean validation report cannot judge artistic quality.

## Core workflow

1. Establish the base, profile, material, usable top, row, orientation and delivery mode. Inspect the requested keys and their neighbors. Preserve the latest approved design outside the requested scope. Use [novelty controls](novelties.md) for counts, targets and alternatives.
2. Translate the brief into a focal subject, an action and a supporting shape. Choose a consistent edge treatment, weight, viewpoint, lighting direction and palette. Assign each ink a role. Keep new novelties image-only unless lettering is requested.
3. Choose density and detail independently. A restrained set can have one intricate scene. Reserve the strongest composition for the widest suitable key. Give nearby keys quieter shapes. Protect letter recognition, arrow directions and homing marks.
4. For a focal key, consider at least two arrangements mentally. Choose the one that reads best at actual size, uses the available width and fits the set. Block out the silhouette, then add only details that change recognition, movement or depth.
5. Study references for technique only. Never copy third-party paths, distinctive arrangements, library IDs or entire designs. Keep references private. Create fresh geometry for the user's theme. If a built-in motif conflicts with the brief, supply original layers for every affected key.

## Gesture and character

For living subjects, soft forms and illustrated scenes, follow [organic drawing](organic-art.md). Decide what the subject is doing before choosing shapes. Vary pose, weight, gaze, expression and framing across focal keys. Preserve identity through proportions, signature features and ink treatment. Avoid repeatedly stamping the same head with different props unless repetition is intentional. A portrait on Esc, a forward lean on Enter and a resting pose across Space can belong to one coherent set. Retain exact geometry for mechanical subjects, intentional grids and directional cues.

## Scale and composition

| Surface | Approach |
| --- | --- |
| 1u, Esc, navigation | One distinctive contour with a generous internal opening. Small accents must survive reduction. |
| Arrows | Design one directional master and rotate its geometry around the center. Check each resulting tip. Keep weight and optical centers consistent. |
| 1.25u to 1.75u | Use a compact emblem or one connected gesture. Distinguish paired modifiers by orientation or complementary shapes. |
| Enter, Backspace, Shift | Compose across the width. Use a diagonal, a route, a horizon or a foreground silhouette to connect the scene. Keep a strong directional cue where helpful. |
| Spacebar | Plan the focal area, transitions and ends together. Vary scale and spacing. Reserve quiet space around the focal point and avoid a row of equally weighted stamps. |
| ISO, vertical or unusual caps | Inspect the actual outline and rotation. A bounding rectangle may include unusable space. Recompose for the shape. |

For example, on a river-themed Enter, a bridge can follow the width, one arch can frame a passing boat, and a short reflection can imply water. At 1u, reduce the idea to the arch and a single opening. On Space, let the river connect two banks at different depths. Reuse the visual language while changing the composition.

## Drawing helpers

To use the optional [vectors.py](scripts/vectors.py) helpers, run a working Python script with the skill's `scripts` directory on the import path. Build geometry in local units, then use `illustration.vector` to place each ink in millimeters. Save the resulting layer dictionaries in the recipe. No imports or extra fields go into Playground JSON.

For example, a small charm with an opening and a separate glint on Esc:

```python
from vectors import combine, draw, ellipse, star
from illustration import vector

body = draw((50, 5), (86, 38), (98, 50, 86, 62),
            (50, 95), (14, 62), (2, 50, 14, 38))
charm = combine(body, ellipse(50, 50, 16).reverse())
center = 1 * 19.05 / 2 + 0.1  # Replace 1 with the key width in units.
layers = [vector(center, charm, 6, "GR002", dx=-1.4),
          vector(center, star(50, 50, 46, 20, 4), 2.8, "BL002", dx=3.1, dy=-2)]
recipe = dict(name="Charm", novelties=1, noveltyKeys=["BGN001"],
              noveltyArt={"BGN001": layers}, overrides={"BGN001": {"cap": "BL023"}})
```

- `draw((x,y), ...)` closes the contour. Each following tuple holds a line endpoint, a quadratic control and endpoint, or two cubic controls and endpoint (2, 4 or 6 numbers).
- Use `ellipse(cx,cy,rx,ry)` (omit ry for a circle), `box(x,y,width,height,radius)`, `star(cx,cy,outer,inner,tips)`, `heart()` and `cloud()`. The last two use a 100 by 100 frame. Customize the silhouette to the theme.
- `shape.transform(pivot=(50,50), mirror=True, scale=0.8, angle=30, dx=120, dy=0)` returns a new shape. Operations run in that order. Angles are clockwise degrees. Mirroring flips winding. Use `.reverse()` to restore it when needed.
- `combine(a,b)` groups contours without merging boundaries. For a hole, fully enclose the inner contour and wind it opposite the outer one. Check intersections and print gaps. Use `.path()` for raw path data.
- `vector(center, shape, height, ink, span=100, dx=0, dy=0)` uses a local frame of span by 100 units. For wide scenes increase span and plan the width as `height * span / 100` mm. The helper does not crop, fit or shrink artwork. Place layers back to front and run normal validation.

For placement along curves, tapered strokes, reflected sectors, tiling and actual unions, intersections or subtractions, the [advanced toolkit](vector-tools.md) offers reusable functions.

Freehand paths and custom geometry can stand alone or complement the helpers. Never simplify an idea just to fit the available primitives or examples.

## Drawing original vectors

- Work in a small local coordinate system. Start with a closed outline. Use straight segments for structure and smooth curves for organic forms. Remove redundant points. Keep deliberate corners and avoid accidental self-intersections.
- Combine disconnected shapes of one ink into a compound path when they move together. Start each contour with `M` and close filled contours with `Z`. Reverse the winding of holes relative to the outer contour for nonzero filling. Check the actual fill in Playground. A hole exposes the layers below it, which may differ from the cap color.
- Prefer filled outlines for cables, borders and thin lines. Expand strokes into closed shapes. Do not rely on SVG styling, filters, masks, embedded images or external references. Bake transforms into coordinates and preserve the aspect ratio.
- Put only path data in `vectDef`. Use a positive `vectViewbox` width and height and a positive `vectScale`. A generous viewbox margin can make the subject much smaller than its frame. Include curve extrema in the frame and check nonzero origins.
- For a reusable part, keep one original contour and derive variants by scale, position, reflection or rotation in code. Keep the final paths in the recipe or generator. Give each exported layer a unique ID. See [layer placement](design.md) for anchors and coordinates.

## Depth, color and repetition

Build from the background toward the viewer. Separate layers for independent motion, different inks or deliberate occlusion. Preserve their order. A dark lower silhouette offset slightly from a lighter one can suggest depth. Keep the offset consistent with the lighting and wide enough to print. Use a limited number of flat tones for shadow, body and highlight.

For optical patterns, repeat a contour along a controlled axis. Vary one property at a time, such as phase, scale or color. Calculate the spacing at the tightest bend. Avoid narrow alternating stripes and fine seams. If the design becomes noisy, reduce repetitions or merge adjoining shapes.

Check each visible boundary, including ink against ink. A foreground detail may disappear against an underlying shape even when both pass the cap contrast check. Avoid touching edges that form accidental tangents. Keep intentional overlap warnings visible and inspect the actual paths before accepting them.

## Complexity and production

Count visible contributions, ignoring empty template slots. A single compound path can be more intricate than a dozen simple layers. Neither path length nor layer count is a quality target. Local stress tests cover a 13-layer mosaic in six colors and a long sampled contour. They establish serialization behavior only.

For a nominal 19.05 mm unit, estimate the size of a feature in millimeters as `featureUnits * 0.1905 * vectScale / viewBoxHeight`. For example, a two-unit bridge in a 100-unit frame at scale 40 is about 0.15 mm wide. Enlarging the bridge to five units gives about 0.38 mm without changing the overall size. Use the [print checklist](validation.md#print-review) for screening thresholds and material handling.

Inspect small islands, thin bridges, pinched curves, reversed lettering, sharp tips and gaps between colors. Increase openings, blunt fragile tips, merge small islands or remove secondary accents before shrinking the entire design. When simplifying, retain the gesture that makes the key recognizable.

## Final review

- Can the main silhouette be identified at keycap size? Does the eye follow one composition across a wide key? If the pieces feel unrelated, redraw the connecting structure. Adding more icons rarely fixes the problem.
- Compare neighboring and repeated caps. Check the smallest and widest examples, layer order, off-center weight, cropping and unintentional repetition. Preserve the user's approved details and inspect detached alternatives too.
- Generate and validate the final JSON. Compare geometry, count decorated caps and verify unrelated keys against the accepted baseline. Check material, fit, contrast, overlap and print risks even when warnings are absent. Skip local previews unless requested.
- If a risk remains, identify the key, likely visible defect and a practical remedy. Distinguish local checks from Playground rendering and physical proof. Never claim a successful print from a valid JSON file.
