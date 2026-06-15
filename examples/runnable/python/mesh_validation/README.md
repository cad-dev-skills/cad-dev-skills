# Runnable Mesh Validation Example

This example is the first runnable credibility slice for `cad-dev-skills`.

It uses only the Python standard library plus `pytest` for tests. The point is not
to replace Trimesh, Open3D, CGAL, or OpenCascade. The point is to prove the CAD
contract in a minimal, inspectable implementation:

1. Generate valid and broken mesh fixtures.
2. Detect duplicate vertices, open boundaries, non-manifold edges, and degenerate faces.
3. Refuse volume on invalid meshes.
4. Return a structured validator result matching `schemas/validator-result.schema.json`.

## Run

From the repo root:

```bash
python -m pytest examples/runnable/python/mesh_validation
```

## Files

- `mesh_contract.py` - validator result dataclasses.
- `mesh_validate.py` - topology checks and strict volume calculation.
- `test_mesh_validation.py` - pytest coverage using `fixtures/mesh`.

The fixtures are generated in Python under `fixtures/mesh/` so they can be reviewed,
changed, and regenerated without opaque binary CAD files.
