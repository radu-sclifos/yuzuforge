# Advanced vector toolkit

The optional [vector_tools.py](scripts/vector_tools.py) module extends the [drawing helpers](artwork.md#drawing-helpers). Choose any drawing method that best serves the composition, including a custom approach to operations covered here. Import only the tools needed. They return ordinary shapes or sampled points. Keep the final paths in the recipe. No additional packages, new Playground fields or fixed visual style are required.

## Example: a moon and a tapered trail on Enter

The example uses a 300 by 100 drawing frame on the standard 2.25u Enter. Shapes share one ink on a dark cap. The star centers follow the curve at equal distances along its sampled length.

```python
from vectors import ellipse, star, combine
from vector_tools import difference, route, ribbon, along
from illustration import vector

moon = difference(ellipse(49, 50, 42), ellipse(68, 34, 36))
wind = route((93, 73), (150, 73, 185, 15, 284, 28))
tail = ribbon(wind, 11, 5)
sky = route((105, 44), (155, 12, 208, 12))
lights = along(star(0, 0, 10, 5, 4), sky, 4, orient=False)
scene = combine(moon, tail, lights)
layer = vector(2.25 * 19.05 / 2 + 0.1, scene, 9, "GR002", span=300)
recipe = dict(name="Moonwake", material="PBT", novelties=1, noveltyKeys=["BGN057"],
              noveltyArt={"BGN057": [layer]}, overrides={"BGN057": {"cap": "BL023"}})
```

## Routes and variable strokes

- `route(start, *segments, tolerance=0.1)` takes the same absolute line, quadratic and cubic tuples as `draw`. It stays open. Use the resulting point list for both placement and strokes.
- `along(motif, points, count, anchor=(0,0), orient=True)` places the motif anchor on the route. Positive x follows the local tangent. Use `anchor=(50,50)` for a centered 100-unit motif. The first and last copies land on the endpoints, so leave a margin. One copy sits halfway.
- `ribbon(points, width, end_width=None)` creates a filled strip with flat ends. Width is the full thickness in drawing units. Supply two positive widths for a taper or `width=lambda t: 6 + 12*t*(1-t)` for a swell. The function samples normalized distance at route vertices. Add intermediate points for variations on straight spans. Use gentle curves and keep widths below tight bends. Sharp reversals raise an error. Check for self-crossings on wide strokes.

## Symmetry and procedural patterns

- `radial(ellipse(50,22,6,14), 8)` turns a single petal around (50,50). Optional `pivot`, `start` and `sweep` set the center and angles in degrees. The sweep excludes its end. Use `reflect=True` with an asymmetric half-sector to mirror it about the vertical axis through the pivot before repeating. Keep copies inside their sectors.
- `tile(motif, columns, rows, dx, dy, stagger=0, alternate=False)` offsets odd rows by stagger and optionally mirrors alternating cells around local x=0. Center the motif at the origin for alternating patterns. A factory such as `lambda i,j: ellipse(12,12,5+(i+j)%3)` can vary each cell. Use `intersection(pattern, box(0,0,300,100))` to trim a panel. Avoid tiny fragments at the edges.

## Filled operations

Use `union(a,b)`, `difference(a,b)` and `intersection(a,b)` on closed shapes. Each operand uses nonzero winding. A fully enclosed subtraction makes a hole. Disjoint parts remain separate contours. Test `shape.contours` before placement and omit an empty result. For independent same-ink pieces prefer `combine` to preserve curves and keep paths short. For overlapping pieces use union if opposite winding could cancel fill.

Clipping approximates Beziers with straight edges. The optional tolerance is in drawing units (default 0.1, about 0.009 mm at 9 mm frame height). Coordinates use the export grid of four decimal places. Intersections use rational arithmetic before final rounding. Avoid almost coincident edges and simplify large patterns before clipping. If vertices collapse, enlarge the gap or simplify the contour. A smaller tolerance improves curve sampling but increases path length and cannot restore a detail below export precision.

Inspect the narrowest gaps, sharp tips and joins using the existing [print review](validation.md#print-review). Geometry checks cannot certify physical printing.
