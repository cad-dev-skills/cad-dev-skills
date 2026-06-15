# Documentation Templates (CAD)

Reference for `cad-documentation-writer/SKILL.md`. Copy and fill.

## 1. Validator documentation template
```markdown
# <Validator name>

## What it checks
<engineering question, e.g. "Minimum wall thickness across the part">
Threshold semantics: <pass condition + boundary inclusivity, e.g. "wall ≥ min_mm; exactly min_mm passes">

## Units & tolerances
- Input units: <mm | in | …>
- Output units: <…>
- Tolerance parameters: <name, meaning, default> (all tolerances are parameters, not constants)

## Representation & preconditions
- Representation: <mesh | B-Rep>
- Required: <watertight? manifold? valid solid?> — behavior if violated: <raises X / returns error verdict>

## Algorithm
<method + error characteristics; e.g. "inward ray casting at sampled points; min over samples">
Determinism: <how the verdict is made reproducible>

## Output schema
| field | type | units | meaning |
|---|---|---|---|
| verdict | enum | — | pass / fail / warning / not_applicable / error (error = validator could not run) |
| measured_value | float | <unit> | <…> |
| threshold | float | <unit> | <…> |
| locations | list | <unit> | offending entities/points |
| params_used | object | — | tolerance, direction, density |

## Limitations & failure modes
- False negatives: <what it can miss>
- False positives: <what it over-flags>
- Sampling/degeneracy notes: <…>
- Mesh measurements carry tessellation error: <yes/no>

## Example
\`\`\`python
r = check_X(geom, min_mm=1.0, tol_mm=0.01)   # explicit units + tolerance
assert r.verdict in {"pass","fail"}
\`\`\`

## Fixtures
| fixture | represents | proves |
|---|---|---|
| <name> | <valid/invalid case> | <behavior> |
```

## 2. Geometry-API documentation template
```markdown
# <function/class>

## Purpose
<one sentence>

## Coordinate conventions
Handedness: <right/left> ; Up-axis: <Z/Y> ; Units: <mm…> ; Transform: <column/row, pre/post-mult>

## Signature
<exact signature with units in parameter names or docstring>

## Preconditions / postconditions
<input validity required; guarantees on output>

## Error characteristics
<exact | float+tolerance | sampled (bounds)>; tolerance params + defaults.

## Errors raised
<exception types and when>

## Example
<runnable, explicit units + tolerance>
```

## 3. Report-schema documentation template
```markdown
# Validation report schema (v<major.minor>)

Each finding:
| field | type | units | required | notes |
|---|---|---|---|---|
| validator | string | — | yes | which check |
| verdict | enum | — | yes | pass/fail/error |
| measured_value | number | <unit> | when verdict≠error | the measurement |
| threshold | number | <unit> | yes | spec compared against |
| units | string | — | yes | unit system |
| locations | array | <unit> | when verdict=fail | entity ids / coords for traceability |
| params_used | object | — | yes | tolerance, direction, density |
| limitations | string | — | recommended | known miss/over-report modes |

Versioning: bump minor for added optional fields, major for breaking changes. Goldens record the schema version.
```

## 4. Fixture-set documentation template
```markdown
# Fixtures

| fixture | representation | valid? | defect (if any) | used by |
|---|---|---|---|---|
| unit_cube | mesh | yes | — | volume, watertight tests |
| open_cube | mesh | no | missing face (open shell) | precondition tests |
| nonmanifold_cube | mesh | no | edge shared by 3 faces | manifold tests |
| sliver_tri | mesh | no | zero-area triangle | degeneracy tests |
| inch_cube | mesh | yes | unit trap (×25.4) | unit-bug tests |

Generation: <in-code generator vs committed file>; keep small + reproducible.
```

## Style rules
- Specify behavior, don't market it ("max chord deviation 0.01 mm", not "highly accurate").
- Units and tolerances appear before usage examples.
- The limitations section is mandatory for anything that returns an engineering verdict.
