# DFM Checklist & Rule Tables

Reference for `dfm-manufacturing-checks/SKILL.md`. **Values below are typical starting ranges, NOT authoritative.** Always use the real spec for the chosen material/machine/shop. Each rule maps to a deterministic geometric check (route to cad-validator-designer).

## Injection molding
| Rule | Typical range | Geometric check | Why |
|---|---|---|---|
| Draft angle | >= 0.5-2 deg per side; more for texture/depth | signed angle(face normal, pull dir) by core/cavity side | release from mold |
| Wall thickness | often ~1-3 mm, resin-specific | wall-thickness validator on valid solid | fill, cooling, warp |
| Wall uniformity | variation often < ~25% | min/max/nominal wall map with stated formula | sink, warp, residual stress |
| Sink risk | thick sections often > ~2x nominal | local thickness clusters, thick-to-thin transitions, rib/boss bases | shrink marks and visible depressions |
| Internal corners | radius often >= ~0.5x wall | min internal fillet radius | fill + stress concentration |
| Rib thickness | often ~0.5-0.6x wall | rib web thickness vs nominal wall | sink on opposite face |
| Rib height/spacing | project/tooling-specific; often height limited and spacing several wall thicknesses | rib height from parent wall, spacing to adjacent ribs/bosses, sidewall draft | fill, ejection, sink, tool strength |
| Boss wall/core | boss wall often ~0.6x nominal and cored | cylindrical feature OD/ID, wall ratio, core-hole detection, local base thickness | sink, cooling, screw/insert feasibility |
| Boss support | gussets/ribs per load and sink constraints | support rib/gusset recognition, root radius, height | strength without heavy mass |
| Shutoff angle | often >= ~3-5 deg, toolmaker-specific | shutoff face angle to pull/parting, land width, knife-edge risk | avoids side action while protecting tool steel |
| Undercut | none unless side-action/lifter/shutoff accepted | normal vs pull plus exit occlusion and exemption classification | tooling complexity/cost |
| Parting-line consistency | user/tooling assumption required | side assignment, draft sign, zero-draft/tangent regions, unclassified undercuts | validates the tooling assumption behind draft/undercut |

For the detailed workflow and report contract, see the deep-dive file for each process:
`injection-molding-checks.md`, `cnc-machining-checks.md`, `sheet-metal-checks.md`, `additive-manufacturing-checks.md`.

## CNC machining
| Rule | Typical range | Geometric check | Why |
|---|---|---|---|
| Internal corner radius | ≥ tool radius (no sharp internal corners) | min concave radius vs tool | end mills can't cut sharp inside corners |
| Pocket depth | L/D ≤ ~3–4× tool dia | depth vs accessible tool dia | tool deflection/reach |
| Min feature/wall | ≥ ~0.5–1 mm (material-dependent) | min wall validator | breakage during machining |
| Tool access | all faces reachable by tool axis | reachability/occlusion along candidate axes | non-reachable = needs more setups or impossible |
| Undercuts | avoid or use T-slot/lollipop cutters | undercut validator | special tooling |
| Holes | standard drill sizes, depth ≤ ~10× dia | radius + depth | drill availability/runout |
| Text/engraving | depth + tool-tip constraints | feature size vs tool | legibility/feasibility |

## Sheet metal
| Rule | Typical range | Geometric check | Why |
|---|---|---|---|
| Bend radius | ≥ material thickness (≈ 1×t) | inner bend radius vs thickness | cracking on tight bends |
| Min flange length | ≥ ~4× thickness | flange length | grip in brake / formability |
| Hole-to-bend | ≥ ~2.5× thickness + radius | distance hole→bend line | hole distortion |
| Hole-to-edge | ≥ ~2× thickness | distance hole→edge | tearing |
| Uniform thickness | single gauge | thickness consistency | process assumption |
| Bend relief | present at partial bends | relief-cut detection | tearing at bend ends |
| K-factor / allowance | material-specific | flat-pattern unfold math | correct flat blank size |

## 3D printing
| Rule | Typical range | Geometric check | Why |
|---|---|---|---|
| Min wall | FDM ~0.8–1.2 mm; SLA ~0.5 mm; SLS ~0.7 mm | min wall validator | structural/printable |
| Min feature | ≥ nozzle/laser spot | feature size vs resolution | resolvability |
| Overhang | support if > ~45° from vertical (process-specific) | angle(face normal, build dir) | sag without support |
| Bridging | span ≤ printer capability | unsupported horizontal span | droop |
| Support access | supports removable | accessibility of support contact | post-processing |
| Trapped volume | drain/escape hole for SLA/SLS | enclosed-void detection | resin/powder gets trapped |
| Tolerance | process-specific (often ±0.1–0.3 mm) | route to tolerance-gdt-review | fit |

## Cross-cutting interactions to flag
- **Thick↔thin transitions:** sink/warp (molding), residual stress, uneven cooling. Check for abrupt wall changes.
- **Sharp internal corners:** stress concentration everywhere; impossible in CNC below tool radius; poor fill in molding.
- **Direction sensitivity:** draft, undercut, overhang all depend on pull/parting/build direction — never evaluate without it.
- **Mesh vs exact:** DFM on a tessellated mesh inherits chord error; for tight thresholds prefer B-Rep or state the error band.

## Honesty rules
- Always print: "thresholds assume process X, material Y; source: <user spec | typical range>".
- Never output "manufacturable: yes" — output per-rule measured vs threshold and let the engineer decide.
- Offer typical ranges to unblock design discussion, clearly labeled as non-authoritative.
