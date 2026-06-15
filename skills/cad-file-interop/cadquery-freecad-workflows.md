# CadQuery / FreeCAD Workflows

Use this reference when a workflow uses CadQuery or FreeCAD to generate B-Rep
fixtures, export STEP, import STEP, validate simple solids, or debug common
OpenCascade-based exchange failures.

CadQuery and FreeCAD both sit on OpenCascade. That makes them useful for
repeatable CAD fixtures and practical STEP checks, but a successful API call is
still not an engineering verdict. Always export/import, count topology, check
validity, confirm units, and record tolerances before measuring or using a
shape downstream.

API names here are grounded in CadQuery's current docs and FreeCAD Part API
docs/source. Check installed versions before pasting into production.

## Core Rule

Use CadQuery to generate small, deterministic valid fixtures. Use FreeCAD or
OpenCascade/pythonOCC to independently validate imported STEP files. Keep dirty
fixtures explicit: either generate the defect in a controlled kernel workflow or
store a tiny known-bad STEP with its defect documented.

Do not treat a CadQuery model, a FreeCAD document object, or a STEP file as a
valid solid until the shape passes the B-Rep gates:

1. Non-null shape.
2. Expected entity counts.
3. Expected number of solids.
4. Closed shell/solid status.
5. Kernel validity check.
6. Bounding-box sanity check in the expected units.
7. Volume only after the previous gates pass.

## CadQuery Fixture Generation

CadQuery is best for compact parametric fixtures: boxes, plates, holes,
fillets, bosses, draft-like tapers, and small assemblies. Use explicit units in
the script and file name. CadQuery exports STEP in millimeters by default, and
the `unit` / `outputUnit` options control model-unit assumptions and STEP header
units.

Valid single-solid fixture:

```python
from pathlib import Path
import cadquery as cq

UNITS = "MM"
TOL_MM = 0.01


def bracket_fixture():
    return (
        cq.Workplane("XY")
        .box(40.0, 20.0, 8.0)
        .faces(">Z")
        .workplane()
        .hole(6.0)
    )


def validate_cq_shape(shape):
    if shape.isNull():
        raise ValueError("null shape")
    if not shape.isValid():
        raise ValueError("invalid shape")
    solids = shape.Solids()
    if len(solids) != 1:
        raise ValueError(f"expected one solid, got {len(solids)}")
    if not shape.Closed():
        raise ValueError("shape is not closed")

    bbox = shape.BoundingBox(TOL_MM)

    return {
        "units": UNITS,
        "tolerance_mm": TOL_MM,
        "solids": len(solids),
        "faces": len(shape.Faces()),
        "edges": len(shape.Edges()),
        "volume_mm3": shape.Volume(),
        "bbox": bbox,  # serialize fields according to your CadQuery version
    }


out = Path("fixtures/generated/bracket_mm.step")
out.parent.mkdir(parents=True, exist_ok=True)
part = bracket_fixture()
shape = part.val()
metadata = validate_cq_shape(shape)
part.export(str(out), unit=UNITS)
```

Round-trip in CadQuery:

```python
roundtrip = cq.importers.importStep("fixtures/generated/bracket_mm.step", unit="MM")
roundtrip_shape = roundtrip.val()
roundtrip_metadata = validate_cq_shape(roundtrip_shape)
```

Guidance:

- Use `cq.importers.importStep(...)`, not a guessed all-lowercase function name.
- Use `.export("file.step", unit="MM")` for Workplane objects.
- Use `.export("file.stp", cq.exporters.ExportTypes.STEP)` or `"STEP"` when the
  extension is not recognized automatically.
- Use `.val()` only when the Workplane is expected to contain one object. If the
  fixture intentionally contains multiple solids, count and report them.
- Use `Shape.isValid()`, `Shape.isNull()`, `Shape.Closed()`, `Shape.Solids()`,
  `Shape.Faces()`, `Shape.Edges()`, `Shape.Volume()`, and
  `Shape.BoundingBox(...)` for simple gates.

## FreeCAD STEP Validation

FreeCAD's `Part.Shape` is a practical independent checker for STEP files in
local workflows and CI jobs that can run `freecadcmd`.

Minimal validation script:

```python
from pathlib import Path
import Part


def read_step_shape(path):
    shape = Part.Shape()
    shape.read(str(path))  # IGES, STEP, or BREP
    return shape


def validate_freecad_shape(shape, *, run_bop_check: bool = False) -> dict:
    errors = []

    if shape.isNull():
        errors.append("shape is null")

    if not shape.isValid():
        errors.append("shape is invalid")

    try:
        # Pass a positional bool for broad FreeCAD-version compatibility.
        shape.check(run_bop_check)
    except Exception as exc:
        errors.append(f"shape.check failed: {exc}")

    solids = list(shape.Solids)
    faces = list(shape.Faces)
    edges = list(shape.Edges)

    if len(solids) != 1:
        errors.append(f"expected one solid, got {len(solids)}")

    if not shape.isClosed():
        errors.append("shape is not closed")

    return {
        "ok": not errors,
        "errors": errors,
        "shape_type": shape.ShapeType,
        "solids": len(solids),
        "faces": len(faces),
        "edges": len(edges),
        "closed": shape.isClosed(),
        "valid": shape.isValid(),
        "volume_mm3": shape.Volume if not errors else None,
    }


shape = read_step_shape("fixtures/generated/bracket_mm.step")
report = validate_freecad_shape(shape, run_bop_check=True)
if not report["ok"]:
    raise SystemExit(report)
```

Round-trip export from FreeCAD:

```python
shape = read_step_shape("fixtures/generated/bracket_mm.step")
shape.exportStep("fixtures/generated/bracket_roundtrip_freecad.step")
```

Run headless:

```bash
freecadcmd validate_step.py fixtures/generated/bracket_mm.step
```

Guidance:

- Use `Part.Shape().read(path)` for STEP/IGES/BREP reads when you need the shape
  object directly.
- Use `shape.exportStep(path)` for simple shape export.
- Use `shape.check(False)` for the normal structural check and `shape.check(True)`
  when a slower BOP check is justified.
- `shape.Volume` is meaningful only after valid/closed/solid gates pass.
- `shape.isClosed()` is necessary but not sufficient; pair it with
  `shape.isValid()` and `shape.check(...)`.

## Fixture Strategy

Recommended fixture set:

| Fixture | Tool | Purpose | Expected gates |
|---|---|---|---|
| `box_mm.step` | CadQuery | baseline valid solid | 1 solid, valid, closed |
| `hole_bracket_mm.step` | CadQuery | faces/edges, cylindrical hole | 1 solid, valid, closed, nonzero volume |
| `two_body_assembly_mm.step` | CadQuery Assembly | assembly/entity-count checks | multiple components; do not assume one solid |
| `roundtrip_freecad.step` | FreeCAD | import/export regression | counts and bbox stay plausible |
| `known_open_shell.step` | documented dirty fixture | validation failure path | invalid or not one valid closed solid |

For dirty B-Rep fixtures, prefer:

- A tiny known-bad STEP committed with a `README` that states source, units,
  defect, and expected failure.
- Generated topology fixtures from `fixtures/brep/` for pure topology tests.
- OpenCascade/pythonOCC scripts when you need precise low-level corruption.

Avoid "corrupting" by arbitrary text editing of STEP files. It creates parser
tests, not geometry-validity tests.

## Common Failure Modes

| Symptom | Likely cause | Response |
|---|---|---|
| CadQuery export opens but FreeCAD reports invalid | CadQuery operation produced dirty OCCT topology | run `Shape.isValid()` before export; isolate operation |
| STEP round-trip changes scale | `unit` / `outputUnit` mismatch or STEP header conversion | log internal unit and export unit; bbox sanity check |
| FreeCAD volume is zero | shell/open shape, not a closed solid | check `Solids`, `isClosed()`, `isValid()`, `check(...)` |
| Assembly imported as one body | fused export mode or downstream flattening | export assembly default when preserving components matters |
| Face IDs change after export/import | topological naming is not stable through STEP | match by geometry/metadata, not face index alone |
| BOP check is slow or noisy | boolean/interference analysis is heavier than basic validity | reserve `check(True)` for boolean-readiness gates |
| STL exported for validation | mesh-grade format lost exact faces | validate B-Rep before tessellation; record chord/angular tolerance |

## Source Links

- CadQuery importing/exporting files: https://cadquery.readthedocs.io/en/latest/importexport.html
- CadQuery class reference: https://cadquery.readthedocs.io/en/latest/classreference.html
- FreeCAD Part API docs: https://freecad-python-stubs.readthedocs.io/en/latest/autoapi/Part/index.html
- FreeCAD `TopoShapePyImp.cpp` source: https://raw.githubusercontent.com/FreeCAD/FreeCAD/main/src/Mod/Part/App/TopoShapePyImp.cpp
