# Support

## Where to get help

**GitHub Issues** is the right place for anything listed below. Open one at
`https://github.com/cad-dev-skills/cad-dev-skills/issues`.

| Problem | Label to use |
|---|---|
| A skill contains a factual or technical error | `wrong-domain-knowledge` |
| A code example uses an incorrect or non-existent API | `api-mismatch` |
| You want to request a new skill or topic area | `new-skill-proposal` |
| You need a geometry fixture the library doesn't have | `fixture-request` |
| The validator result schema needs to change | `validator-schema-change` |
| Anything else (general question, unclear docs) | `question` |

Issue templates are provided for the first five categories in
`.github/ISSUE_TEMPLATE/`.

## What to include in a report

For domain-knowledge or API errors, quote the exact text that is wrong and
provide the correct version with a citation (OCCT/CGAL/Trimesh docs, the
relevant standard, a paper). A fix without a citation will be slower to merge.

For fixture requests, describe:
- The failure mode you need (e.g., "micro-edge below kernel tolerance on a
  STEP-imported fillet").
- Whether you need a mesh fixture, a B-Rep fixture, or both.
- Units and expected topology count.

## Response time

This is an open-source project maintained on a best-effort basis. Expect a
response within a week for most issues; critical correctness bugs (factual
geometry or GD&T errors) are prioritized.

## Scope

This repository provides AI agent skills and reference material for CAD/geometry
development. It does not provide:

- Support for specific CAD software (CATIA, SolidWorks, NX, Creo).
- Support for commercial geometry kernel licensing (Parasolid, ACIS).
- Professional CAD/CAM consulting or engineering services.
- Guaranteed coverage of every edge case in a given standard.

For questions about the skills' domain accuracy (GD&T, manufacturing tolerances,
kernel behavior) that don't fit the issue labels, open a Discussion instead of
an Issue.

## Maintainer

Maintained by [Siddhesh Parab](https://github.com/aiwithsiddhesh) · [LinkedIn](https://www.linkedin.com/in/parab-siddhesh/)

Response time is best-effort. Critical correctness bugs (factual geometry or GD&T errors) are prioritized.
