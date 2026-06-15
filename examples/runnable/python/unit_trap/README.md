# Unit-Trap Demo: the 16387× Volume Bug

A 1-inch cube whose coordinates are measured as millimetres produces a volume
of 1.0 mm³ instead of 16387.06 mm³ (1 in³). The error factor is 25.4³ ≈ 16 387
because the length scale mistake cubes into volume.

This is the most common silent data-loss bug in CAD pipelines that mix unit
systems or import STL/OBJ files (which carry no unit metadata).

## Run

No external dependencies required — uses the in-repo fixture library only.

```bash
python examples/runnable/python/unit_trap/unit_trap_demo.py
```

Expected output:

```
============================================================
Unit-trap demo: 1-inch cube, volume measured without conversion
============================================================
  Coordinate range (raw):  0.0 – 1.0000 (1 inch, stored as 1.0)
  Wrong volume (no unit conversion):  1.000000 mm³
  Expected volume (1 in³ → mm³):      16387.064000 mm³
  Ratio (expected / wrong):           16387.06×  ≈ 25.4³ = 16387.06

After applying the 25.4× conversion at import:
  Coordinate range (mm):  0.0 – 25.4000
  Correct volume:         16387.064000 mm³
  Match expected:         True

Rule: convert units at the import boundary, log the factor,
      and sanity-check the bounding box before computing anything.
```

## What this demonstrates

- `unit_trap_demo.py` creates a 1-inch cube via the fixture library (stored as
  coordinate range 0–1), computes volume without conversion (wrong), then applies
  the 25.4× factor at import and re-measures (correct).
- The bounding-box sanity check is the fastest way to catch a unit bug before
  it propagates to volume, mass, interference, or DFM checks.

## Related skills

- `/cad-debugging-assistant My volume is 16387× too big.`
- `/cad-file-interop My STL imports at the wrong scale.`
- `/geometry-math Explain the unit scale factor in this volume computation.`
