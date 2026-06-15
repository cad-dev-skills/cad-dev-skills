# Validator Result Schema

CAD validators must return structured, measured, located results. A prose-only
"pass" or "fail" is not enough to debug a part or defend an engineering decision.

Canonical schema: [`schemas/validator-result.schema.json`](../schemas/validator-result.schema.json).

Required fields:

| Field | Purpose |
|---|---|
| `verdict` | `pass`, `fail`, `warning`, or `not_applicable` |
| `measured_value` | Deterministic measurement or counts behind the verdict |
| `threshold` | Criterion used for the verdict |
| `units` | Units for measurements, or `count` / `mixed` |
| `locations` | Geometry entities or points tied to the issue |
| `params_used` | Tolerances, units, switches, and algorithm parameters |
| `geometry_metadata` | Bounding box, counts, representation, validity flags |
| `limitations` | Known false positives/negatives or representation caveats |

Recommended field:

| Field | Purpose |
|---|---|
| `issues` | One or more specific findings with severity, code, message, and locations |

Rules:

- Counts compare exactly; measurements compare with explicit tolerance.
- Mesh measurements must state tessellation limitations.
- STL/OBJ-derived results must state assumed units.
- Preconditions must be enforced before dependent measurements such as volume.
