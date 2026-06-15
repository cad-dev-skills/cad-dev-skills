## What this changes

<!-- One paragraph: what was wrong or missing, and what this PR does about it. -->

## Checklist

### Domain correctness
- [ ] All numeric values carry explicit units and tolerances (no bare floats)
- [ ] Loop/face orientation claims are kernel- and parameterization-relative (not global CCW/CW)
- [ ] AP242 described accurately (PMI/semantic exchange; not a reliable feature-tree transfer)
- [ ] DFM claims state which process they apply to; processes without deep coverage are labelled checklist-only
- [ ] Any library API calls verified against current upstream docs (library + version noted below)

**Library/version verified against:** <!-- e.g. pythonOCC 7.7.2, CadQuery 2.4, Trimesh 4.x -->

### Validator schema (if touching schemas/ or validator output)
- [ ] New fields use stable, dot-namespaced `code` values (e.g. `mesh.open_shell`)
- [ ] `verdict` uses only: `pass | fail | warning | not_applicable | error`
- [ ] `error` verdict includes `error_detail`; `fail`/`warning` include `locations`
- [ ] `schema_version` is `"1.0"` (bump if breaking change, open a schema-change issue first)

### Runnable proof (if adding or changing a validator/fixture/example)
- [ ] Deterministic geometry engine used (not AI assertion): <!-- name it -->
- [ ] Fixture added or existing fixture updated
- [ ] `pytest` passes locally: `python -B -m pytest -p no:cacheprovider`
- [ ] Limitations stated (false negatives, sampling assumptions, tessellation error where applicable)

### Docs / discovery
- [ ] `docs/skill-index.md` updated if skill added or renamed
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
- [ ] `node bin/cad-dev-skills.js list` still shows all skills
- [ ] `node bin/cad-dev-skills.js install --agent all --dry-run` succeeds
