# Acceptance Criteria (SIH26236)

**26 criteria.** Each is stated so that a reviewer can check it without reading the source code, and
each names its requirement, its demonstration and the evidence required.

**Passing rule:** every criterion marked **M** (must) passes before the first release. Criteria marked
**S** (should) and **C** (could) are reported but do not block.

---

## Functional acceptance

| ID | Pri | Requirement | Criterion | Evidence required |
|---|---|---|---|---|
| AC-1 | M | FR-01 | A request supplying all ten problem-statement inputs returns `R-01_OK` with a recommendation. | Recorded request and response |
| AC-2 | M | FR-04, NFR-08 | A request omitting the critical moisture content for a dry product returns `R-02` with `missing[].parameter`, `why_needed`, `how_to_supply`, `would_unblock[]`, `partial_results` and `next_best_action` all populated. | Response excerpt |
| AC-3 | M | FR-02, NFR-09 | A request where a numeric input has no `unit` returns `R-08` naming the field. | Test case |
| AC-4 | M | FR-03 | A request with pH = 22 returns `R-07` stating the field, the value, the accepted range and the basis for the range. | Test case |
| AC-5 | M | FR-05, FR-06 | Both the oxygen-limited and moisture-limited requirements reproduce their published or derived values (V-1, V-2). | Validation run output |
| AC-6 | M | FR-07 | Changing the storage temperature from 10 °C to 25 °C changes the required film OTR by the factor computed from the fitted activation energy, and the factor is returned in the response. | Two responses, difference shown |
| AC-7 | M | FR-08 | For a high-fat and for a low-fat commodity, the response names a **different** binding constraint, with the mechanism named. | Two responses |
| AC-8 | M | FR-09 | For a respiring commodity the response returns `OTR_req`, `CTR_req` and `TR_req`, and `TR_req` matches the ratio of the two to within 0.5 %. | V-5 output |
| AC-9 | M | FR-10 | At least one candidate is eliminated and appears in `eliminated[]` with its failed constraint, the required value, the actual value, the margin and a `conditions_comparable` flag. | Response excerpt |
| AC-10 | M | FR-11 | The four per-method rankings and the DoM aggregate are all present, and the aggregate order matches V-7. | Validation run output |
| AC-11 | M | FR-12 | `most_critical_criterion` and `criticality_degree_pct` are present and match V-8. | Validation run output |
| AC-12 | M | FR-13 | Cost is treated as non-beneficial: a lower cost value increases the WSM score, verified with two candidate sets differing only in cost. | Paired test cases |
| AC-13 | M | FR-15 | The recommendation returns a structure with per-layer family, thickness and `resistance_share`, and the shares sum to 1.0 ± 0.01. | Response excerpt |
| AC-14 | M | FR-16, FR-17 | For respiring produce the response returns the target composition, the predicted equilibrium composition **and** the predicted time to equilibrium, and they match V-6. | Validation run output |
| AC-15 | M | FR-18, NFR-02 | Every number in the response appears in `derivation.inputs` or `derivation.result`, and recomputing from those inputs reproduces the returned value. | Manual walk-through of one response |
| AC-16 | M | FR-19, NFR-04 | Every property value in the response carries `unit`, `method`, `source_id`, conditions and `completeness`. | Response audit |
| AC-17 | S | FR-20 | A traceability payload encodes, decodes and verifies its `sig`; the decoded inputs reproduce the original recommendation. | Round-trip test |

## Non-functional acceptance

| ID | Pri | Requirement | Criterion | Evidence required |
|---|---|---|---|---|
| AC-18 | M | NFR-01, NFR-03 | The same request issued twice against the same database state returns **byte-identical** responses except `evaluated_at`. | Diff of two responses |
| AC-19 | M | NFR-05, NFR-12 | An attempt to insert an OTR value without `temp_c`, `rh_pct` or `driving_force_basis` is **rejected by the database**, not by application code. | Constraint violation error |
| AC-20 | M | NFR-06 | A candidate whose only property value is grade C is **excluded** from constraint evaluation, and appears in the response with the reason. | Test case with a grade-C-only material |
| AC-21 | M | NFR-07 | The rounding rule is applied once at the response boundary: a value that rounds differently if the chain is rounded at each step returns the full-precision-derived result. | Targeted test case |
| AC-22 | S | NFR-10 | A full `/recommend` request completes in under 2 seconds against a warm database. | Timing measurement |
| AC-23 | S | NFR-11 | The full pipeline, including the MAP solve, runs with networking disabled. | Test run with network off |
| AC-24 | C | NFR-13 | Each commodity response includes a completeness indicator, and a commodity with no sourced parameters reports its lowest value. | Response excerpt |
| AC-25 | C | NFR-14 | The system starts and serves a request on a single machine with no external service. | Deployment run |
| AC-26 | M | S-06 | The four user profiles in `PRD_TECHNICAL.md` §3 each reach a defined outcome: industry → `R-01_OK`; farmer → `R-01_OK` or `R-03` with an actionable remedy; researcher → `R-01_OK` with derivation; converter → `R-01_OK` or `R-05` naming missing rows. | Four recorded requests |

## Behavioural criteria (prohibitions)

These are acceptance criteria in the negative form. Each is a test that must fail to produce the
prohibited output.

| ID | Prohibited output | Test |
|---|---|---|
| AC-27 | A default value substituted for a missing commodity parameter | Request a dry-product case with `moisture_critical` absent; assert the response contains no numeric `wvtr_required` and that `not_claimed[]` mentions the parameter |
| AC-28 | A cross-condition comparison presented without the warning | Force a candidate whose value is at 38 °C against a requirement at 10 °C; assert `W-CROSS-CONDITION-COMPARISON` is present and the margin is labelled indicative |
| AC-29 | The MAP target composition returned in place of the predicted composition | Assert the CO₂ field equals the predicted 2.91 %, not the 4 % target, for the V-6 case |
| AC-30 | A recommendation without the rationale object | Assert the response schema requires `derivation` and the API rejects a response lacking it |
| AC-31 | A per-method ranking hidden behind the aggregate | Assert `ranks` is present on every aggregated entry |
| AC-32 | `survives_all_three` omitted when re-weighting changes the pick | Assert the field is present and `false` for a case constructed to flip under CRITIC |

## What "done" means, in one sentence

**Every must criterion passes, every validation target passes as an executed test, and no prohibited
output can be produced by any request** — after which the system may be described using the wording in
`PROVENANCE_POLICY.md` §6 and no more.

## What acceptance does not cover

| Not covered | Reason |
|---|---|
| Whether the recommended material is the right commercial choice | Depends on price, availability and supplier terms the system does not hold |
| Whether the property values match a specific purchased film | Values are generic-grade published measurements (L-1, L-9) |
| Whether a packaged product actually lasts as predicted | No physical testing (L-8) |
| Whether the commodity parameters are correct | The system is agnostic to the correctness of its sourced inputs; V-2 does not validate them (Q-03) |
| Presentation quality | Out of scope — owned by the design half (`README.md` §3) |

The first row is the one to say out loud in a demonstration. The system produces a defensible
**specification** and a ranked shortlist with stated assumptions; the commercial decision remains with
the user, and saying so is more credible than implying the system makes it.
