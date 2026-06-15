---
name: cad-domain-context
description: Foundational CAD/CAM/CAE domain context for software work. Use this skill whenever the user is writing, reviewing, or debugging code that touches 3D models, geometry, meshes, B-Rep solids, CAD file formats, tolerances, units, or manufacturing data — even if they don't name a specific check. Load it first to ground the model in mesh-vs-B-Rep distinctions, the deterministic-validation mindset, and unit/tolerance discipline before applying any specialized CAD skill.
---

# CAD Domain Context

This skill establishes the mental model every other skill in this pack assumes. Read it (and `cad-concepts.md`) before reasoning about any geometry, mesh, solid, file format, or manufacturing problem. It prevents the most common category error in AI-assisted CAD work: treating a tessellated mesh as if it were an exact solid, or vice versa.

## When to use this skill

- The user shares geometry/CAD code and you need shared vocabulary before reviewing it.
- A task mentions "model", "part", "assembly", "surface", "solid", "mesh", or a CAD file extension.
- You're about to give engineering advice and need to confirm units, tolerance, and representation type first.
- Load this skill for any work involving 3D engineering geometry, CAE/CAM pipelines, or CAD validation.

## The core distinction: mesh vs B-Rep

Almost every CAD bug starts with confusing these two representations.

| | **B-Rep (Boundary Representation)** | **Mesh (Tessellation)** |
|---|---|---|
| What it is | Exact surfaces (NURBS, planes, cylinders) bounded by trimmed edges and topology | Triangles/quads approximating a surface |
| Exactness | Mathematically exact within kernel tolerance | Approximate; deviation governed by chord/angle tolerance |
| Use | Parametric modeling, manufacturing, exact measurement | Visualization, FEA preprocessing, 3D printing, fast queries |
| Formats | STEP, IGES, Parasolid (x_t), ACIS (sat), JT | STL, OBJ, 3MF, glTF, PLY |
| "Volume" | Computed analytically | Approximated from triangle soup; depends on watertightness |
| Failure mode | Invalid topology, non-watertight shells, boolean failure | Non-manifold edges, flipped normals, gaps, self-intersection |

**Rule:** Never compute an exact engineering quantity (volume, mass, exact distance, draft angle on a curved face) from a mesh without stating the tessellation tolerance. Never assume a STEP import gave you a valid solid without checking.

## Step-by-step workflow

1. **Identify the representation.** B-Rep or mesh? Parametric (with feature history) or "dumb" geometry? If unknown, say so and ask — do not guess.
2. **Pin down units.** mm? inches? meters? CAD files frequently carry unit metadata that is wrong or absent (STL has none). State the assumed unit explicitly.
3. **Pin down tolerance.** Distinguish *modeling/geometric tolerance* (kernel resolution, e.g. 1e-6 mm), *tessellation tolerance* (chord deviation), and *manufacturing tolerance* (the GD&T spec). They are not interchangeable.
4. **Establish the validation mindset.** Decide what a deterministic engine will verify versus what the AI is allowed to do (plan, explain, scaffold). The AI must never assert "this part is manufacturable" as fact — only a deterministic check can.
5. **Hand off** to the specialized skill with units, tolerance, and representation now explicit — e.g. `/mesh-quality-review`, `/brep-topology-review`, `/cad-code-review`, `/cad-validator-designer`.

## Common mistakes to catch

- Treating STL triangle count as a measure of model accuracy (it isn't — chord tolerance is).
- Assuming a mesh is watertight because it "looks closed" in a viewer.
- Computing volume/centroid from a non-manifold or open mesh and reporting it as exact.
- Mixing units mid-pipeline (importing inches, validating against mm thresholds).
- Assuming feature history survives an export to STEP/STL (it does not; you get geometry only).
- Letting the AI declare engineering pass/fail instead of routing to a deterministic check.

## Output format

When grounding a problem, state explicitly:
```
Representation: [B-Rep solid | B-Rep with feature history | mesh | point cloud | unknown]
Units: [mm | in | m | UNKNOWN — assumed X]
Tolerances in play: geometric=__, tessellation=__, manufacturing=__
Validation owner: [deterministic engine: __ | AI scaffolding only]
```

## Examples

**Example 1 — disambiguation before action**
Input: "Compute the volume of this model.stl and check it's within spec."
Output: "STL is a tessellated mesh with no units and no exactness guarantee. Volume from a mesh is only valid if the mesh is watertight and manifold; the result carries the tessellation error. Before reporting a number I'll (1) assume mm unless told otherwise, (2) run a watertightness + manifold check, (3) report volume with the chord-tolerance-induced uncertainty. I will not assert spec compliance — a deterministic tolerance check owns that."

**Example 2 — representation routing**
Input: "Detect undercuts in this part."
Output: "Undercut detection is meaningful on exact faces with normals. If this is a STEP B-Rep, route to brep-topology-review + cad-validator-designer (pull direction vs face normals). If it's an STL mesh, undercut results are approximate and sensitive to facet normals — flag that explicitly."

## CAD-specific rules

- Always name the representation and units before any numeric claim.
- Geometric tolerance ≠ manufacturing tolerance ≠ tessellation tolerance. Keep them separate.
- Feature history is a modeling-kernel concept; exported geometry is history-free.
- "Looks right in the viewer" is never validation. See `cad-concepts.md` for the full mindset.

## Limitations / what this skill does NOT do

- It does not perform any geometric computation itself — it sets context for skills that do.
- It cannot recover units or feature history that aren't present in the data.
- It does not replace a kernel; it tells you when you need one.

See `cad-concepts.md` for the deterministic-validation philosophy, representation lifecycle, and a glossary bridge.
