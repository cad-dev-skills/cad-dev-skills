---
name: cad-file-interop
description: Reason about CAD file formats and the data lost when converting between them. Use whenever importing/exporting/converting STEP, IGES, STL, OBJ, glTF, DXF, DWG, Parasolid (x_t/x_b), ACIS (sat), JT, or 3MF, when writing CadQuery or FreeCAD STEP import/export workflows, or when diagnosing unit mismatches, missing metadata, format-loss bugs, or "the model imported wrong/empty/scaled". Use this skill for any file-format conversion or import-debug task in a CAD/CAE/CAM context.
---

# CAD File Interop

Every format conversion is lossy in a specific, predictable way. This skill tells you what each format can and cannot carry, what breaks on conversion, and how to debug import failures. The governing distinction: **visualization-grade** formats (mesh, no exact geometry) vs **engineering-grade** formats (exact B-Rep). See `format-risks.md` for the full matrix. For CadQuery/FreeCAD fixture, STEP round-trip, and validation workflows, read `cadquery-freecad-workflows.md` before naming APIs.

## When to use this skill

- Choosing or implementing an import/export path.
- Diagnosing imports that come in empty, scaled wrong, faceted instead of exact, or missing metadata.
- Deciding whether a format is adequate for downstream engineering use vs just display.

## The fundamental split

| Visualization-grade (mesh) | Engineering-grade (exact B-Rep) |
|---|---|
| STL, OBJ, glTF, 3MF, PLY | STEP, IGES, Parasolid, ACIS, JT (JT can hold both) |
| Triangles; no exact surfaces | NURBS/analytic surfaces + topology |
| Fine for display, printing, FEA prep | Required for exact measurement, CAM, parametric edits |

Converting B-Rep → mesh is normal and lossy (tessellation). Converting mesh → B-Rep is **reconstruction**, not a format change, and is approximate. Never promise exact geometry from a mesh source.

## Step-by-step workflow

1. **Identify source and target grade** (mesh vs exact). If crossing from mesh to exact, flag that it's reconstruction.
2. **Check units.** Does the source carry units? (STL/OBJ/PLY: no.) Set and log the assumed unit. Watch for 25.4× / 1000× scale bugs.
3. **Enumerate what's lost.** Feature history, materials/PMI/GD&T, assembly structure, colors, metadata — per the matrix.
4. **For B-Rep imports, plan healing.** STEP/IGES often need sew/heal before they're valid solids (route to brep-topology-review).
5. **Validate after import**, don't assume success: entity counts, bbox sanity (units!), solid vs shell, mesh watertightness.
6. **Pick tessellation tolerance deliberately** when exporting to mesh (chord + angle deviation), and record it.

## Common mistakes to catch

- **Assuming STL has units** — it doesn't; a part can import 25.4× or 1000× off.
- **STL vs STEP confusion** — treating a faceted STL as if it were exact, or exporting STL when CAM needs STEP.
- **No post-import validation** — kernel returns "ok" but produced an open shell or empty body.
- **Losing assembly hierarchy** — exporting a multi-part assembly to STL flattens it to one triangle soup.
- **Dropping PMI/GD&T** — most mesh formats and even IGES can't carry tolerance annotations; STEP AP242 can.
- **Wrong tessellation tolerance** — too coarse loses features, too fine explodes file size and downstream cost.
- **DWG/DXF treated as 3D solids** — they're primarily 2D drafting formats; 3D support is limited/proprietary (DWG).
- **glTF authored in mm imported as meters** (glTF spec default is meters).

## Output format

```
Interop Plan / Diagnosis
Source: <format, grade>  ->  Target: <format, grade>
Units: source=__ target=__ factor=__ (logged)
Lossy crossing? <yes/no> ; reconstruction needed? <yes/no>
Lost on conversion: <history? PMI? assembly? materials? exactness?>
Post-import validation: <entity counts, bbox check, solid/shell, watertight>
Tessellation tolerance (if meshing): chord=__ angle=__
Risks/flags: …
```

## Examples

**Example 1 — "STEP imports as an empty/zero-volume part"**
Likely: faces imported unsewn → open shell → no solid → volume 0. Plan: sew/heal with tolerance, validate as closed solid (brep-topology-review), confirm units from STEP header. Don't report volume until it's a valid solid.

**Example 2 — "Customer sent an STL, we need to CAM it"**
Flag: STL is mesh-grade; CAM wants exact surfaces. Options: request original STEP/Parasolid, or do explicit surface reconstruction (approximate, with deviation reported). Do not silently treat the STL as exact. Also: STL has no units — confirm scale before anything.

## CAD-specific rules

- Always classify source/target as mesh-grade vs engineering-grade.
- STL/OBJ/PLY carry no units — assume, log, and sanity-check the bounding box.
- Mesh → exact is reconstruction (approximate), never a lossless conversion.
- Validate after every import; a successful read is not a valid model.
- Record tessellation tolerance on every B-Rep → mesh export.

## Limitations / what this skill does NOT do

- It doesn't parse proprietary native formats (.sldprt, .CATPart) — those need their vendor SDK or a translator.
- It guides healing but the kernel performs and verifies it (see brep-topology-review).
- Reconstruction quality (mesh→B-Rep) depends on the tool; this skill sets expectations, not results.

See `format-risks.md` for the complete capability/loss matrix and per-format gotchas.
See `cadquery-freecad-workflows.md` for CadQuery/FreeCAD fixture generation, STEP export/import, simple B-Rep validation, and common failure modes.
