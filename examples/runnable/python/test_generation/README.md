# Runnable Proof — cad-test-generator skill

This suite demonstrates the patterns the `cad-test-generator` skill teaches:

- **Boundary-trio** tests: at-threshold, just-above (must pass), just-below (must fail).
- **Invalid-geometry** tests: non-watertight and non-manifold meshes must raise or return error verdicts — never silently produce a number.
- **Golden-file** style: expected values are computed from the fixture definition, not magic literals.

All tests use the existing `fixtures/mesh` library. No external C libraries required.

```bash
# From the repo root
python -B -m pytest examples/runnable/python/test_generation -v
```

## What this proves

The `cad-test-generator` skill produces test structures that:
1. Cover the exact boundary — the point where a validator flips from pass to fail.
2. Reject invalid input before computing anything — precondition gates are tested, not just happy paths.
3. Report measured values alongside verdicts — tests assert on the structured result, not bare booleans.
