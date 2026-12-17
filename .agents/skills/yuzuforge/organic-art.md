# Organic drawing and image-assisted artwork

## Choose a workflow

An explicit choice takes priority. Use direct vectors for offline, vector-only or no-image requests. Use image generation followed by vectorization when requested. In automatic mode, use image assistance for complex new illustrations when the user emphasizes exceptional execution, polish, professional detail or similar quality intent in any language. This applies to novelties and other complex artwork such as borders, patterns or illustrated legends. Focus generation on the actual subject. A simple request for a beautiful palette, a high-quality export, many extras or a clean font does not require an image. Keep unrelated keys and the selected novelty count, mode and placement intact.

If image generation is unavailable, explain this briefly and proceed with original vector drawing for automatic requests. If the image itself is required, tell the user what remains unavailable and offer to use an image they provide. Never claim generation or tracing happened unless it did. Image assistance produces source artwork for the design. Keep the usual no-preview default.

## Direct drawing

Start with the pose, mass and gesture at the intended aspect ratio. For a sleepy subject, let its weight flatten the underside, lift one cheek and let an ear settle against the surface. Capture that gesture with a few unevenly spaced landmarks. Add detail only after the outline works. Draw contours continuously where light or anatomy calls for a smooth transition. Keep deliberate corners at folds, beaks or leaf tips. Avoid mechanical jitter or arbitrary distortions. Geometric subjects can keep crisp lines and exact symmetry.

The optional [organic helpers](scripts/organic.py) produce ordinary closed shapes with cubic Beziers. Mix them with [freehand geometry](artwork.md#drawing-helpers), custom algorithms and unmodified paths. For example, draw a windswept leaf and a separate pressure stroke:

```python
from organic import silhouette, stroke
from illustration import vector

leaf = silhouette([(9, 78), (17, 44), (39, 27), (73, 21), (93, 10),
                   (84, 48), (57, 78), (25, 82)], corners=(0, 4))
vein = stroke([(17, 73), (38, 57), (58, 46), (74, 31)], [6, 9, 7, 5])
layers = [vector(9.625, leaf, 9, "GR002"), vector(9.625, vein, 9, "BL023")]
```

- `silhouette(points, smooth=1, corners=())` interpolates a closed centripetal Catmull-Rom spline. Use zero-based corner indices for abrupt changes of direction. Lower smooth toward zero to shorten handles or reduce overshoot. Preserve openings with opposite winding.
- `stroke(points, width, smooth=1, rounded=True)` fits curved edges around an open gesture. Give the full width in drawing units as one positive number or one per knot. Width changes simulate pressure. Choose rounded or flat ends. Leave space for the end radii. Use separate gestures at sharp turns. Check narrow bends, oversized width changes and accidental crossings.
- Both helpers retain native curves through serialization. Polygon clipping samples curves, so reserve it for actual intersections. Keep raw curves for unrelated contours.

## Image generation and vectorization

1. Plan the usable frame and the physical print size first. Use the host's available image generation tool for an original, isolated illustration or a sheet of compatible motifs as described below. Request a flat front view at the intended aspect ratio, generous margins, clear negative spaces, bold contours, few solid colors and transparent or solid contrasting background. Exclude mockups, keycap edges, shadows, text and texture unless part of the design. Keep separate poses distinct. A user-supplied artwork source can replace generation. Do not send private files to an unrelated service.
2. Inspect the source. Pick a small set of representative source colors and map them to real Yuzu ink IDs using the bundled catalog. Identify the background separately. Preserve the subject's proportions. For complex edges, redraw from landmarks or mix traced shapes with native strokes. Respect asset permissions and never copy third-party set artwork.
3. For flat artwork, [trace_art.py](scripts/trace_art.py) reads non-interlaced 8-bit RGB or RGBA PNG up to 32 MiB, 4,194,304 pixels and 8192 pixels per side. It uses standard Python only. If the source format or style is unsuitable, vectorize by drawing the important contours manually. Keep all source files outside the skill.

```python
from trace_art import trace_png

layers, removed = trace_png("subject.png", {"#fff5dc": "GR002", "#203665": "BL023"},
                            center=2.25 * 19.05 / 2 + 0.1, height=8,
                            background="#00ff00", resolution=256, tolerance=1)
```

4. Replace the sample swatches, background and dimensions for the source and key. Omit background for transparent images. The tracer skips alpha below 128 and assigns other pixels to the nearest supplied RGB sample. It groups by ink in palette order. The longest side is sampled at up to `resolution` pixels (maximum 512). Simplification tolerance is in sampled pixels. Review `removed` for discarded islands or holes smaller than `min_area` (default 4 sampled square pixels). Lower this threshold to preserve important features, then enlarge or redraw them if needed.
5. For soft single-ink silhouettes try `smooth=0.6` and inspect extrema. The default zero keeps simplified polygon boundaries. Smoothing or simplifying adjacent ink regions separately can introduce seams, change holes or clip fine features. Prefer a continuous backing silhouette with deliberate foreground details when edges must meet. Check ink against ink, physical size, number of points and layer order. Simplify a noisy source before tracing again.
6. Save the finished layer dictionaries under `noveltyArt` or the appropriate key override. The latter requires unique layer IDs. Keep all intermediate images, prompts and workflow settings out of Playground JSON. Run the existing layout, material, contrast and [print checks](validation.md#print-review). Inspect the curves and report specific risks. Briefly identify the method used when image assistance was requested or triggered.

## Sprite sheets

When multiple illustrations need generation, group compatible subjects on one source image if each has enough space for its distinctive details. Plan the poses and frame proportions before choosing a grid. Use the same lighting, line weight and palette across the set. Give wide scenes, tiny intricate features or visually independent subjects their own source whenever that improves the result. Draw simpler accents directly when useful. There is no image budget, fixed grid or required technique unless the user specifies one.

1. Reuse existing artwork first. For palette-only changes, remap ink IDs in the accepted layers. For a revised pose, keep the other layers and regenerate or redraw only the changed motif. Save the original sheet, key-to-region mapping, palette and tracing options alongside the working recipe, outside the skill and the import JSON.
2. Request a flat, evenly spaced grid with distinct poses in reading order, generous empty gutters, no separators, shadows, labels or keycap mockups. Choose a transparent or contrasting solid background. Inspect the returned image for actual placement, missing subjects and stray marks. Never assume the generator followed the grid exactly.
3. Decode the PNG once. Select zero-based (column, row) from the top left. Each selection is sampled independently at its own aspect ratio and resolution. A source can mix sizes and manually adjusted crops.

```python
from trace_art import SpriteSheet

sheet = SpriteSheet("poses.png", columns=2, rows=2)
inks = {"#fff5dc": "GR002", "#203665": "BL023"}
art, removed = {}, {}
for uid, cell in [("BGN001", (0, 0)), ("BGN014", (1, 0))]:
    art[uid], removed[uid] = sheet.trace(sheet.cell(*cell), inks, center=9.625,
                                          height=8, resolution=384, margin=2)
```

4. Adapt IDs, inks and physical dimensions to the actual keys. For opaque backgrounds pass the sampled background hex as in `trace_png`. The default one-pixel margin checks the original region before sampling. If ink enters the gutter or a subject is off-center, pass adjusted pixel bounds `(left, top, right, bottom)` instead of `sheet.cell(...)`. Right and bottom are exclusive. Use `margin=0` only for intentional edge contact after inspection. A clear border cannot detect a missing detail or another isolated subject inside the crop.
5. When row boundaries drift, find the clear horizontal gaps independently in each column. A shared cut can slice a tall subject and pick up part of its neighbor. If every cell fails the margin check, inspect the gaps and background before lowering the margin. Keep a little clear space at each edge, then size the subject for the actual key.
6. Check each crop and removed-ring count against the source. If a sheet loses expression, merges features or crowds the design, switch that motif to a dedicated image or bespoke curves. Keep the approved siblings. Assign the finished layers to the intended keys, preserve the requested novelty count and placement, and follow the same validation and print review as single images.

## Layering illustrated sets

Choose poses by aspect ratio. A close portrait can read on Esc, a gesture with a prop can anchor Enter, and a reclining pose can follow the length of Space. Use direct vector accents to extend a scene across a wide key without stretching the central subject. Carry its line weight into simpler symbols on smaller keys. Distinct actions and silhouettes help related poses feel like a set.

For a character with a dark outline, try one continuous backing silhouette, then group light fills and accent colors by ink. Keep the same crop, center, frame and scale for the registered layers. Preserve internal openings that reveal the backing. Sample the source colors per pose. Omit unused accent samples when intermediate edge colors produce stray fragments.

Review overlap and contrast warnings at the visible boundaries. The checker compares a fill to the bare key even when an outline separates them. Verify that the backing actually covers the intended area and that fine gaps survive at print size. A cap-colored detail over a dark shape may be deliberate. Keep warnings visible and flag uncertain edges. A successful import confirms the specific rendering only.
