# Example: CadQuery Fixture -> STEP -> FreeCAD Validation

This example shows the intended workflow for a small B-Rep fixture pipeline.
CadQuery generates a deterministic valid part, STEP is the exchange boundary,
and FreeCAD validates the imported shape before any volume or downstream check.

## Generate With CadQuery

```python
import cadquery as cq

part = (
    cq.Workplane("XY")
    .box(40.0, 20.0, 8.0)
    .faces(">Z")
    .workplane()
    .hole(6.0)
)

shape = part.val()
assert not shape.isNull()
assert shape.isValid()
assert shape.Closed()
assert len(shape.Solids()) == 1

part.export("hole_bracket_mm.step", unit="MM")
```

## Validate With FreeCAD

Run with `freecadcmd`, not normal Python, unless FreeCAD is installed as an
importable Python module in your environment.

```python
import Part

shape = Part.Shape()
shape.read("hole_bracket_mm.step")

errors = []
if shape.isNull():
    errors.append("null shape")
if not shape.isValid():
    errors.append("invalid shape")
try:
    shape.check(True)
except Exception as exc:
    errors.append(str(exc))
if len(shape.Solids) != 1:
    errors.append(f"expected 1 solid, got {len(shape.Solids)}")
if not shape.isClosed():
    errors.append("not closed")

if errors:
    raise SystemExit(errors)

print({
    "shape_type": shape.ShapeType,
    "solids": len(shape.Solids),
    "faces": len(shape.Faces),
    "edges": len(shape.Edges),
    "volume_mm3": shape.Volume,
})
```

## Expected Report Shape

```json
{
  "verdict": "pass",
  "units": "mm",
  "geometry_metadata": {
    "source_tool": "CadQuery",
    "validation_tool": "FreeCAD",
    "format": "STEP",
    "solids": 1,
    "closed": true
  },
  "limitations": "STEP round-trip validates topology, not feature history or stable face IDs."
}
```

## What This Catches

- Unit/export mistakes before downstream measurement.
- CadQuery operations that produce invalid OCCT topology.
- STEP imports that are shells/compounds instead of one valid closed solid.
- Topological-name assumptions that break after exchange.
