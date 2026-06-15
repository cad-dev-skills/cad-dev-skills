# Runnable B-Rep Topology Fixture Example

This example validates the generated B-Rep fixture library at a topology-contract
level. It does not heal geometry or replace OpenCascade/Parasolid/ACIS. It checks
the fixture conditions that CAD kernels care about before volume, mass, meshing,
or booleans:

1. Closed shell: every shell edge is used by exactly two faces.
2. Manifold shell: no edge is used by three or more faces.
3. Orientation consistency: shared edges are used in opposite directions.
4. Loop closure: each face loop is contiguous and closed.
5. Kernel tolerance: micro-edges and geometry gaps above tolerance are reported.

## Run

From the repo root:

```bash
python -m pytest examples/runnable/python/brep_topology
```

## Files

- `brep_validate.py` - lightweight topology checks returning validator-result-shaped dicts.
- `test_brep_fixtures.py` - tests for valid and intentionally broken B-Rep fixtures.

Use a real CAD kernel for production validity verdicts. These fixtures are for
repeatable agent and documentation tests.
