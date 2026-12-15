# Selection Algorithm Specification (SIH26236)

How candidates are filtered, ranked and explained. Based on the two archived selection studies:
`P01_Sanyang_Sapuan_2015` (rule-and-constraint with a normalized score) and `P03_Mahajan_2023`
(four MCDM methods aggregated by degree of membership, with sensitivity analysis).

---

## 1. Shape of the algorithm

```
    candidates ──▶ §2 hard constraints ──▶ survivors ──▶ §3 normalize ──▶ §3 four rankings
                        │                                                      │
                        └──▶ eliminations (reported)                            ▼
                                                                          §3.4 DoM aggregate
                                                                                │
                            §6 sensitivity ◀──── §5 re-weight ◀──────────────────┤
                                                                                ▼
                                                                    §7 structure + thickness
                                                                                ▼
                                                                     §8 explained recommendation
```

Two rules govern the whole pipeline:

1. **A hard constraint is never traded against a score.** A film that fails the WVTR ceiling cannot be
   rescued by being cheap or recyclable. Constraints are pass/fail; scores order the passers.
2. **Eliminations are reported.** The list of what was excluded and why is part of the answer. A user
   who cannot see that PET was excluded for permeability cannot learn the one thing the tool is for.

## 2. Hard constraints

Derived from the five failure modes the PS names (*moisture absorption, oxidation, microbial spoilage,
texture degradation, nutrient loss*).

| ID | Constraint | Test | Failure mode it prevents |
|---|---|---|---|
| HC-01 | WVTR ceiling | `WVTR_film ≤ required_WVTR` (moisture-gain-limited products) | moisture absorption — texture and crispness loss |
| HC-02 | WVTR floor | `WVTR_film ≥ required_WVTR` (moisture-loss-limited products) | dehydration, wilting, weight loss |
| HC-03 | OTR ceiling | `OTR_film ≤ required_OTR` (oxygen-sensitive products) | oxidation — rancidity, pigment and vitamin loss |
| HC-04 | OTR band | `OTR_min ≤ OTR_film ≤ OTR_max` (respiring produce) | anaerobic conditions below, no atmosphere modification above |
| HC-05 | Transmission ratio | film `OTR:CTR` within tolerance of `TR_req` (§3.3 of `PHYSICS_SPEC.md`) | CO₂ accumulation to injurious levels |
| HC-06 | Temperature capability | material service range contains the storage temperature | structural failure, seal failure |
| HC-07 | Sealability | a seal temperature range exists for the structure at the storage condition | package failure, a real and common cause of loss |
| HC-08 | Food-contact class | the structure's contact layer is of a food-contact-eligible family | regulatory non-compliance |
| HC-09 | Storage-type compatibility | ambient / chilled / frozen band compatibility (I-10) | phase behaviour failure — brittle films at frozen temperature |
| HC-10 | Mechanical adequacy | tensile and dart impact above the threshold set by transport conditions (I-09) and fill weight | puncture and abuse damage in distribution |

**HC-08 is a flag, not an adjudication** (limit L-9). The system identifies the constraint and names the
regime; it does not certify a material.

### 2.1 Constraint data requirements

Each constraint needs a stored value and each stored value needs conditions:

| Constraint | Needs | Available? |
|---|---|---|
| HC-01, HC-02 | WVTR at the storage temperature and RH | Partially — only at 38 °C/90 % RH for the three measured polymers (L-1, L-2) |
| HC-03 | OTR at the storage temperature | Partially — at 10 °C and 25 °C |
| HC-05 | CTR at the same conditions | Partially — 10 °C and 25 °C |
| HC-06 | Material service-temperature range | **Absent** — must be entered from a graded source; tracked in `OPEN_QUESTIONS.md` Q-04 |
| HC-07 | Seal temperature range | Available for BOPP, PVC, LDPE |
| HC-08 | Contact-layer family classification | Derivable from the family name; regime reference absent |
| HC-09 | Storage-band compatibility table | **Absent** |
| HC-10 | Tensile, elongation, tear, dart impact | Available for BOPP, PVC, LDPE |

### 2.2 MAP suitability gate (produce only)

For a respiring commodity, before any ranking:

| Step | Test |
|---|---|
| 1 | Does a target atmosphere exist for this commodity? If not → refusal R-03 |
| 2 | Is a passive system feasible at all — does some film/area combination give `Y^eq` inside the tolerated band? If not → refusal R-04 with the nearest achievable composition |
| 3 | Compute `OTR_req`, `CTR_req`, `TR_req` (`PHYSICS_SPEC.md` §3.3) |
| 4 | Candidates must satisfy HC-04 and HC-05; perforation is available as a design lever rather than a separate candidate set |
| 5 | Report the predicted equilibrium composition, not only the target (§3.5 of `PHYSICS_SPEC.md`) |

### 2.3 Elimination report

For every eliminated candidate:

```
{ material_id, family, failed_constraint_id, required_value, actual_value, units, conditions,
  source_of_actual, margin }
```

`margin` lets the report say *"PET fails HC-01 by 6–10×"* rather than *"PET fails"*. The magnitude is
the educational content.

## 3. Ranking

### 3.1 Criteria directions

| Criterion | Direction | Unit | Notes |
|---|---|---|---|
| Barrier performance (OPR, WVPR) | beneficial | rating or measured value | In the archived MCDM study these are graded ratings; here they may be computed from measured permeabilities — the derivation must be stated |
| Melting / service temperature | beneficial | °C | |
| Tensile strength | beneficial | MPa | machine and transverse direction kept separate, then combined by the stated rule |
| Tensile modulus | beneficial | GPa | |
| Elongation at break | beneficial | % | |
| Cost | **non-beneficial** | currency·kg⁻¹ (dated) | |
| Recyclability class | beneficial | ordinal | family-level only (limit L-7) |
| Biodegradability rating | beneficial | ordinal 1–5 | from the archived grading scale (Excellent = 5 … Poor = 1) |

### 3.2 Normalization

Normalization choice changes the ranking; the archived study states this explicitly and cites 31
published methods. Therefore:

- The normalization used for each technique is a **stored configuration**, not a code constant.
- The exact per-technique normalization given in the source's Table 2 must be transcribed verbatim from
  the PDF before implementation (tracked in `OPEN_QUESTIONS.md` Q-05). Until then, the implementation
  uses the standard forms with the direction handling below and records that it does so.

Direction handling, standard forms:

```
beneficial:      n_ik = (r_ik − min_k) / (max_k − min_k)      or   r_ik / max_k
non-beneficial:  n_ik = (max_k − r_ik) / (max_k − min_k)      or   min_k / r_ik
vector (TOPSIS): n_ik = r_ik / sqrt( Σ_i r_ik² )
```

**Rule:** the same normalization family is applied to all criteria in a run, and the family used is
returned in the response so a reviewer can re-run it.

### 3.3 The four methods

Per `P03_Mahajan_2023` Eqs. 3–11.

| Method | Quantity | Rank rule |
|---|---|---|
| **WSM** | `p_i = Σ_k w_k · n_ik` | highest first |
| **WPM** | `q_i = Π_k (n_ik)^{w_k}` | highest first |
| **WASPAS** | `Q_i = (p_i + q_i) / 2` | highest first |
| **TOPSIS** | `v_ik = w_k·n_ik`; `S⁺_i = ‖v_i − V⁺‖`; `S⁻_i = ‖v_i − V⁻‖`; `P_i = S⁻_i / (S⁺_i + S⁻_i)` | highest `P_i` first |

TOPSIS ideals: for a beneficial criterion `V⁺` is the maximum and `V⁻` the minimum; for a
non-beneficial criterion `V⁺` is the **minimum** and `V⁻` the maximum.

**Why four and not one.** They disagree, and the disagreement is informative. In the archived study,
PLA ranks first under WSM, WPM and WASPAS while **TOPSIS ranks PHB first** and PLA never takes the top
spot under TOPSIS at all. If only one method were used the answer would depend on an arbitrary choice.

### 3.4 Degree-of-membership aggregation

The four rankings are combined by how often each alternative occupies each rank position, weighted by
the number of rank positions:

```
DoM_i = ( Σ_k ( N_k,i ) · ( N − k + 1 ) ) / ( Σ_k ( m · ( N − k + 1 ) ) )
```

where `k` indexes rank positions, `N_k,i` is the number of methods placing alternative `i` at position
`k`, `N` is the number of alternatives, and `m` is the number of methods. The weights `(N − k + 1)`
express that agreement on a high rank is worth more than agreement on a low one. Alternatives are
ordered by `DoM`.

**The formula above is the standard form of the method as described in the source. The exact printed
expression must be confirmed against the PDF before implementation** (`OPEN_QUESTIONS.md` Q-05). What
is fixed either way is the behaviour: agreement across methods at the top of the ranking wins, and a
single dissenting method must be visible in the output rather than averaged away.

## 4. Criteria weights and the eight criteria

Baseline weighting follows the archived study's equal-weights-to-primary-criteria scheme:

```
w_j = 1 / N_PC                       (primary criteria)
w_k = w_j / N_SC_j                   (each primary's secondary criteria share it equally)
```

With the criteria in §3.1 grouped as: **Barrier** (OPR, WVPR) · **Thermal** (service temperature) ·
**Mechanical** (tensile strength, modulus, elongation) · **Cost** (cost) · **Sustainability**
(recyclability, biodegradability), the eight criteria resolve to weights of 1/5 for the four
single-criterion primaries and 1/10 each for the three mechanical criteria and the two barrier criteria
under the baseline scheme.

Weights are **never** presented as objective truth. They are a stated scheme, and §6 reports what
happens when they change.

## 5. Weighting schemes and rank survival

Three schemes are computed for every request (FR-14):

| Scheme | Method | Character |
|---|---|---|
| **EW-PC** | equal weight to each primary criterion, divided equally among its secondary criteria | subjective but transparent; the baseline |
| **Entropy** | weights from the dispersion of each criterion's values across candidates | objective; tends to favour criteria that separate candidates |
| **CRITIC** | weights from both contrast and conflict between criteria | objective; penalises redundant criteria |

Then: **rank survival** — is the DoM top pick the same under all three schemes? The response reports:

```
top_pick_baseline, top_pick_entropy, top_pick_critic, survives_all_three (bool),
ranking_movement (per alternative, by scheme)
```

A recommendation whose top pick does not survive re-weighting is reported as such. The archived study
found exactly this behaviour: PLA held the top DoM rank under every scheme **except CRITIC, where it
fell to second**. A system that reported only the baseline would have concealed that.

## 6. Sensitivity and the most critical criterion

Per `P03_Mahajan_2023` Eqs. 21–23, following Triantaphyllou:

| Quantity | Definition |
|---|---|
| `δ′_k,i,j` | minimum relative change in criterion `k`'s weight that interchanges alternatives `i` and `j`; `NFS` when no weight change can do it |
| `D′_k` | criticality degree: the smallest `|δ′|` for criterion `k` |
| `SCC_k` | sensitivity coefficient, `1 / D′_k` |

Order criteria by `SCC` descending. The **most critical criterion** is the first in that order.

**Reference values to reproduce** (V-8): the source finds **WVPR** is the most critical criterion, that
**lowering WVPR's weight by 14.1 %** makes PHB the preferred polymer instead of PLA, and the sensitivity
order **WVPR > cost > elongation at break > tensile strength > oxygen permeability rating > melting
temperature > tensile modulus**.

**Why this is in the product and not a hidden metric.** It answers the question a packaging engineer
actually asks first — *which of these numbers, if wrong, changes my decision?* — and it converts an
apparently arbitrary weighting choice into a statement about how robust the answer is. That is the
difference between a recommendation and an opinion with a table attached.

## 7. Structure and thickness assembly

1. Take the top-ranked candidate family and any co-equal alternatives.
2. Compose a structure from layers: outer (print, abuse) · barrier (whichever layer carries the
   `OTR`/`WVTR` requirement) · seal (food-contact, sealing layer).
3. For each layer, obtain the permeance and compute its share of total resistance:
   `share_i = (L_i / P_i) / Σ_j (L_j / P_j)`. Report the share — the barrier layer should visibly
   dominate, or the structure is not doing what the ranking implied.
4. Select the thickness of the controlling layer to meet the requirement with a stated tolerance
   direction, using `Π = P/L`.
5. Apply the perforation design for respiring produce (`PHYSICS_SPEC.md` §3.4).
6. Report per-layer thickness, the controlling layer, and the thickness tolerance's effect on the
   requirement.

**Rule:** the structure builder is not allowed to compose a structure whose dominant resistance comes
from a layer whose property data has a low completeness flag. If that is the only option, the response
is refusal **R-05** naming the missing property rows.

## 8. Output contract for the selection stage

```
requirement:            { wvtr_required, otr_required, tr_required, binding_constraint, conditions }
eliminations:           [ { material, constraint, required, actual, margin } ]
rankings:               { wsm: [...], wpm: [...], waspas: [...], topsis: [...] }
aggregated:             [ { material, dom, ranks_per_method } ]
weight_schemes:         { ew_pc: [...], entropy: [...], critic: [...] }
rank_survival:          { survives_all_three, movement }
sensitivity:            { most_critical_criterion, criticality_degree_pct, scc_order }
recommendation:         { structure, layers: [{family, thickness_um, permeance, resistance_share}],
                          predicted_service_values, provenance_refs }
```

Rendered in `API_CONTRACT.md` §6. **No component of this pipeline may emit a material name without this
object**, because a bare name is indistinguishable from a datasheet lookup.
