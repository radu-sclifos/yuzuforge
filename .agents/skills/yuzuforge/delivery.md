# Artwork delivery

Match the user's language. For complex art, give a short warning tied to the affected keys and offer the three choices once. For example:

> Tiny lettering on Enter may be hard to read at keycap size. Image generation can use credits. I recommend Assisted, with a blank Enter and an SVG you position and color in Playground. Integrated puts the drawing in the JSON. Blank leaves Enter empty. Which would you prefer?

Give the notice before generation, adapting it to the actual method and risks. Mention credits only when generating images. Explain how many manual placements are involved when known. For an explicit or delegated choice, give the notice without asking again. A request for a fully decorated, ready-to-import set selects Integrated. A request for a JSON alone can still involve Assisted. Ask about any missing essentials and delivery together, then wait.

## Complex artwork from images

1. Prefer the user's clear source artwork or accepted PNG. For new illustrations, generate a clean transparent PNG at the intended aspect ratio with enough detail for tracing. Use [organic artwork](organic-art.md) for sizing, tracing and sprite sheets. Preserve silhouette, pose, expression, object count and letter forms. Reuse the same artwork for color variants. Check each motif against the brief before conversion. If a defining feature is uncertain, resolve it before spending credits on another attempt.
2. For a transparent single-ink PNG, use the example below from a working script with the skill scripts on the import path. Choose center and height in millimeters for the target surface. Inspect removed contours, holes and small features. Save the resulting layers in the working recipe. For opaque backgrounds or multiple inks use the full tracing workflow and separate inks. Honor a raster-only request and explain that Playground requires an SVG for upload.

```python
from trace_art import trace_ink

layers, removed = trace_ink("subject.png", "PK003", center=9.625, height=9)
```

3. Check the final SVG against the PNG and the brief. Report changes to poses, text or detail. The [Yuzu upload guide](https://fkcaps.notion.site/Custom-image-upload-e5e214dc80c047ada20d97d3418eb2de) requires vector paths. Use a single filled compound path per ink, with holes wound opposite to outer contours. Outline strokes and lettering intended as artwork. Keep each path at or below 100,000 characters. Simplify oversized artwork and recheck it before delivery. Playground assigns the ink after upload.

## Prepare the delivery

Delivery is independent of novelty placement. For extras, target the actual decorated spare IDs in the export. For both, target the decorated board keys. Inspect the final layers, including custom overrides. Avoid selecting an entire group by ID prefix. Keep functional icons and unrelated keys intact.

1. For Blank, generate empty override layers directly when possible. Skip image generation. To clear selected keys in an existing design, use the blank command below.
2. For Integrated or Assisted, generate and validate a full working design with the normal recipe. Keep the recipe and working design for revisions. Reuse accepted vectors and share motifs across color variants. Use an appropriately sized sheet for related new artwork when useful. Tiny source crops can produce stepped outlines and missing features. Redraw important contours before export. Separating an SVG preserves its paths and cannot recover lost details.
3. For Integrated, deliver the full design. For Assisted, run the delivery command and extract the package to a fresh folder. Link the extracted design JSON and the ZIP. Report the blank keys and manual steps, including any text layers. Validate the extracted JSON against the working layout with the chosen material. Review warnings from both stages.

```sh
python scripts/yuzu.py deliver working.json assisted.zip --keys BGN001 BGN057 --material PBT
python scripts/yuzu.py deliver working.json blank.json --delivery blank --keys BGN001 BGN057 --material PBT
```

The ZIP contains design.json, artwork-guide.md and one transparent SVG per vector layer. Each file keeps the layer viewBox and uses the intended dimensions in millimeters. Text is listed in the guide. Use explicit, unrotated left-locked layers. For unsupported placements, adapt the working copy or keep that key integrated with the user's agreement.

Upload each SVG layer with **Add image** and **Upload from disk**, then set its ink, Size and position. Upload can reset Size to 30. A previous multicolor SVG test merged inks, so keep colors separate. Check the final placement on the actual cap.
