# CAD Fixtures

Deterministic geometry fixtures used by runnable examples and regression tests.

Guidelines:

- Prefer generated fixtures over opaque binary files.
- State units, expected topology, expected measurements, and intended failure modes.
- Keep fixtures small enough to inspect in code review.
- Treat invalid geometry as first-class test data, not as accidental broken files.

Current fixture sets:

- `mesh/` - Pure Python triangle-mesh fixtures for watertightness, manifoldness, duplicate vertices, degenerate faces, and volume preconditions.
- `brep/` - Pure Python topology-level B-Rep fixtures for closed shells, open shells, non-manifold edges, micro-edges, and topology/geometry mismatch.
