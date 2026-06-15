# CAD Debugging Playbook

Reference for `cad-debugging-assistant/SKILL.md`. Symptom→cause tables, metadata probes, and visualization recipes.

## Metadata probe (run this first, every time)
```python
def geom_report(mesh, units="mm"):
    bb = mesh.bounds                      # [[minx,miny,minz],[maxx,maxy,maxz]]
    size = bb[1] - bb[0]
    print("units(assumed):", units)
    print("bbox size:", size, "diag:", (size**2).sum()**0.5)   # sane for the real part?
    print("vertices:", len(mesh.vertices), "faces:", len(mesh.faces))
    print("watertight:", mesh.is_watertight)
    print("winding consistent:", mesh.is_winding_consistent)
    print("volume (valid only if watertight):", mesh.volume)
    print("euler number:", mesh.euler_number)   # topology sanity
```
For B-Rep (pythonOCC): count solids/shells/faces/edges, run `BRepCheck_Analyzer`, print the global bounding box and the placement/location transform.

## Symptom → likely cause
| Symptom | Most likely cause | First probe |
|---|---|---|
| Volume ~25.4× / 1000× off (×, not ³) | length unit mismatch | bbox size vs real part |
| Volume ~16387× (25.4³) or 1e9× | unit mismatch cubed in volume | bbox size |
| Volume = 0 or undefined | open shell / not watertight | watertight flag, boundary edges |
| Volume negative | inverted winding/normals | signed volume, winding flag |
| Part in wrong place/orientation | transform chain order/handedness | map known point; det(R) |
| Normals inverted after scaling | normals not inverse-transposed | check transform of normals; det sign |
| Boolean returns input unchanged | non-overlapping (transform bug) or open shell | bbox overlap; validity |
| Boolean fails/crashes | coplanar/tangent faces, tolerance mismatch, slivers | validate inputs; check coplanar |
| NaN normals / distances | degenerate triangle / acos>1 | min triangle area; clamp acos |
| Validator flips near a value | tolerance/boundary inclusivity | boundary trio test |
| Different result each run | non-determinism (FP order/threads/hash) | fix seeds/order; serial run |
| Import looks faceted when expecting exact | mesh-grade format (STL) used | check source format/grade |

## Pipeline bisection checkpoints
```
import → [metadata] → heal/sew → [metadata] → transform/place → [metadata]
       → operation (bool/validate) → [metadata] → export → [re-import + metadata]
```
At each [metadata], compare bbox size, counts, watertight/validity, and units to expectation. The first checkpoint that's wrong localizes the bug. Re-importing your export catches export-side loss (round-trip test).

## Unit-bug fingerprints
| Ratio observed | Meaning |
|---|---|
| 25.4 | inch treated as mm (length) |
| 1/25.4 ≈ 0.03937 | mm treated as inch |
| 1000 | meter treated as mm (or mm as m inverse) |
| 25.4² ≈ 645 | area, inch/mm |
| 25.4³ ≈ 16387 | volume, inch/mm |
| 1e9 | volume, m/mm |

## Transform debugging
- Map the part origin (0,0,0,1) through the full chain; it must land at the intended world position.
- Compute det of the 3×3 linear part: +1 pure rotation, negative ⇒ a mirror slipped in (winding/normals flip).
- Verify a second known point (e.g., a corner) to catch rotation/scale errors translation alone won't reveal.
- Confirm convention: column vs row vectors, pre vs post multiply, handedness, deg vs rad (see geometry-math).

## Minimizing a fixture
1. Isolate the failing part/face from the assembly.
2. Delete geometry until the failure disappears; the last removed piece is implicated.
3. Replace with the simplest synthetic equivalent (one box, two triangles) that still fails.
4. Save it as a named regression fixture documenting the defect (route to cad-test-generator).

## Visualization recipes (catch it with your eyes)
- **Normals:** draw a short line per face along its normal; inverted faces point inward.
- **Boundary edges:** color edges with face-count ≠ 2 (red = boundary/hole, magenta = non-manifold).
- **Boolean failure:** render both bodies semi-transparent + their intersection curve; coplanar overlaps and gaps become obvious.
- **Section:** clip through the suspect region to inspect internal walls/voids.
- **Degeneracy heatmap:** color triangles by area or aspect ratio to spot slivers.

## Logging discipline
Log units, tolerance, direction, and library versions with every run. A bug report without those is usually irreproducible. Prefer structured logs (the validator's result schema) so failures are diffable.
