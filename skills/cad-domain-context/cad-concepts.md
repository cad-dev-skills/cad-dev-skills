# CAD Concepts — Supporting Reference

A reference companion to `SKILL.md`. Read sections as needed.

## Table of contents
1. The deterministic-validation philosophy
2. Geometry vs topology
3. The representation lifecycle
4. Units and the metadata trap
5. The three tolerances
6. Feature history vs evaluated geometry
7. Quick glossary bridge

---

## 1. The deterministic-validation philosophy

The governing principle of this entire skill pack:

> **AI can plan, explain, and generate code, but deterministic geometry engines must verify engineering truth.**

Why this matters concretely:

- A language model can produce a plausible-sounding "this wall is 1.8 mm thick, which passes." That sentence has the same surface form whether it's true or hallucinated. An engineer cannot tell the difference by reading it.
- A deterministic check (ray sampling, medial-axis distance, sphere-fitting) produces a number that can be reproduced, unit-tested, and audited.
- Therefore: the AI's job is to **write and explain the checker**, design fixtures, and reason about edge cases. The **checker's job** is to assert pass/fail.

Practical consequences:
- Never emit "this part is manufacturable / in tolerance / watertight" as a standalone claim. Emit the code that decides it, plus the conditions under which that code is trustworthy.
- Every validator must be reproducible: same input + same tolerance → same verdict.
- Prefer exact/robust predicates over float heuristics where correctness matters (see computational-geometry/robustness-rules.md).

## 2. Geometry vs topology

- **Geometry** = the shape math: a plane's equation, a NURBS surface's control net, a point's coordinates.
- **Topology** = the connectivity: which edges bound which face, which faces form a shell, which shells bound a solid.

A model can have valid geometry but broken topology (two surfaces that should share an edge but don't, leaving a sliver gap), or valid topology referencing degenerate geometry (a face whose surface collapsed to a line). Both are "invalid" but for different reasons and need different fixes. B-Rep validators must check both.

## 3. The representation lifecycle

```
Parametric model (feature tree, sketches, constraints)
        │  evaluate
        ▼
B-Rep solid (exact surfaces + topology)   ← STEP, IGES, Parasolid, ACIS, JT
        │  tessellate (chord/angle tolerance)
        ▼
Mesh (triangles)                          ← STL, OBJ, 3MF, glTF, PLY
        │  sample / voxelize
        ▼
Point cloud / voxel grid
```

Information is **lost downward and never recovered upward**. You cannot reconstruct exact NURBS from an STL except by approximation (reverse engineering), and you cannot recover the feature tree from a STEP file. Know where in this chain your data sits.

## 4. Units and the metadata trap

| Format | Carries units? | Trap |
|---|---|---|
| STEP | Yes (length unit in header) | Often mm; some exporters write inches or unitless |
| IGES | Yes (global section, flag 1) | Frequently ignored by importers |
| STL | **No** | Pure numbers; consumer must assume a unit |
| OBJ | No | Same as STL |
| 3MF | Yes (millimeter by spec default) | Better than STL but still assumed if absent |
| glTF | Yes (meters by spec) | A model authored in mm imported as meters is 1000× off |

**Rule:** On import, log the unit you assumed. On a 1000× or 25.4× volume surprise, suspect a unit mismatch first.

## 5. The three tolerances

1. **Geometric / modeling tolerance** — the kernel's notion of "same point" (e.g., 1e-6 to 1e-7 m). Governs whether two vertices merge, whether an edge is closed.
2. **Tessellation tolerance** — max chord deviation (and/or max angle) between the exact surface and its triangle approximation. Smaller = more triangles = closer to truth.
3. **Manufacturing tolerance** — the GD&T / dimensional spec the physical part must meet (e.g., ±0.1 mm). This is an *engineering requirement*, not a computational setting.

Confusing these produces nonsense like "the mesh deviates by 0.05 mm so the part fails the ±0.1 mm tolerance" — the tessellation error is a property of your discretization, not the part.

## 6. Feature history vs evaluated geometry

- **History-based** (parametric): the model is a recipe (extrude, fillet, pattern). Editable, regenerates on parameter change. Lives in native formats (.sldprt, .prt, .CATPart) or partially in STEP AP242.
- **Evaluated / "dumb"**: just the resulting B-Rep or mesh. No recipe. This is what most interop formats carry.

If a task says "change the fillet radius," you need history. If it says "measure the fillet radius," evaluated geometry suffices.

## 7. Quick glossary bridge

| Term | One-line meaning |
|---|---|
| Vertex | A 0D point in topology |
| Edge | A 1D curve bounded by vertices |
| Loop | An ordered set of edges bounding a face |
| Face | A bounded region of a surface |
| Shell | A connected set of faces |
| Solid | A volume bounded by one or more closed shells |
| Manifold | Every edge shared by exactly two faces |
| Watertight | Closed with no gaps; encloses a volume |
| NURBS | Non-Uniform Rational B-Spline; the general parametric surface/curve |
| Tessellation | Approximating a surface with flat facets |

See `docs/cad-glossary.md` for the full glossary.
