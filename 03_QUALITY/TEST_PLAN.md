# Test Plan (SIH26236)

How the validation targets and acceptance criteria are turned into executable tests, and what else must
be tested for the system to be trustworthy.

**Framework:** pytest. **Rule:** a validation target is a test, not a checklist item. If
`VALIDATION_PLAN.md` says a number must reproduce, there is a test asserting that number.

---

## 1. Test levels

| Level | Scope | Runs on | Purpose |
|---|---|---|---|
| **L1 Unit** | One function | every commit | Formula correctness in isolation |
| **L2 Golden** | One relationship end to end, fixed inputs → published outputs | every commit | The validation targets |
| **L3 Integration** | Request → response through the full pipeline | every commit | Contract compliance, refusals, provenance |
| **L4 Data validation** | The database contents | every ingestion | Provenance completeness, constraint enforcement |
| **L5 Property** | Invariants over generated inputs | nightly | Catches errors fixed cases miss |
| **L6 Regression** | Previously fixed defects | every commit | Nothing silently returns |

## 2. Unit tests (L1)

### Chemistry and units

| ID | Test | Assertion |
|---|---|---|
| T-01 | Molar conversion | 2.25 mg O₂ → 1.576 cm³ at STP; source quotes 1.58 |
| T-02 | Air driving force | `2.0 × 0.0437 × 0.209 = 0.01827` |
| T-03 | 100 % O₂ basis | `0.2 / 0.209 = 0.957` |
| T-04 | `ΔC` → per-day | `25.7 × 24 = 616.8` |
| T-05 | `g·100 in⁻²·day⁻¹` → `g·m⁻²·day⁻¹` | factor 15.5 reproduced |
| T-06 | `mil` → µm | 3.6 mil = 91.44 µm |
| T-07 | Converter round-trip | A → B → A is lossless to 1e-12 |
| T-08 | Arrhenius rejects Celsius | Passing a Celsius value raises rather than silently computing |
| T-09 | Kelvin/Celsius boundary | Conversion applied exactly once; no double conversion |

### Physics

| ID | Test | Maps to |
|---|---|---|
| T-10 | Oxygen-limited forward | V-1a |
| T-11 | Oxygen-limited inverse | V-1b |
| T-12 | Oxygen-limited from package OTR | V-1c |
| T-13 | Moisture-limited requirement | V-2 |
| T-14 | Halving the area doubles the requirement | invariant |
| T-15 | Doubling the shelf life halves the requirement | invariant |
| T-16 | Heiss–Eichner forward | V-3 (partial, see Q-01) |
| T-17 | Sorption model refused outside its a_w range | `R-09` |
| T-18 | Permeance `P/L` | `0.112/0.040 = 2.80` |
| T-19 | Laminate series resistance | resistance shares sum to 1.0 |
| T-20 | Removed-disc area | `(π/4)·Σ d²N` |
| T-21 | Arrhenius fit from a pair | V-4a, all three polymers, both gases |
| T-22 | Paired-point factor | V-4a factors 3.08 / 2.91 / 3.05 |
| T-23 | Extrapolation flagged | Correction outside the fitted range raises `W-EXTRAPOLATED` |

### MAP solver

| ID | Test | Maps to |
|---|---|---|
| T-24 | `OTR_req` from Eq. 10 | V-5 |
| T-25 | `CTR_req` from Eq. 11 | V-5 |
| T-26 | `TR_req` from Eq. 12 | V-5 |
| T-27 | Consistency: `CTR_req / OTR_req` equals `TR_req` | V-5, the four-equation check |
| T-28 | Equilibrium pair (Eqs. 13–14) algebraically consistent | internal |
| T-29 | Solver reproduces the predicted column | V-6 assertion 1 |
| T-30 | Solver relates to the measured column within tolerance | V-6 assertion 2 |
| T-31 | Equilibrium time at four temperatures | V-6 |
| T-32 | Fill-weight sensitivity at 0.90 kg / V_f 740 ml | V-6 assertion 4 |
| T-33 | CO₂ target **not** substituted for the prediction | AC-29 |
| T-34 | `W_p : A_p` design ratio in 12.47–15.23 | V-6 additional |

### Selection

| ID | Test | Maps to |
|---|---|---|
| T-35 | WSM top rank | V-7 |
| T-36 | WPM top rank | V-7 |
| T-37 | WASPAS top rank | V-7 |
| T-38 | TOPSIS top rank differs from the others | V-7 (the dissent) |
| T-39 | DoM aggregation order | V-7 |
| T-40 | Non-beneficial direction | AC-12 |
| T-41 | Normalization choice changes the ranking, and the choice is returned | documented behaviour |
| T-42 | Entropy and CRITIC weights computed | V-8 prerequisite |
| T-43 | Most critical criterion | V-8 |
| T-44 | Criticality degree 14.1 % | V-8 |
| T-45 | SCC ordering | V-8 |
| T-46 | Rule-based normalized score, four applications | V-9 |
| T-47 | Constraint filter never relaxed to produce a result | `R-04` behaviour |

## 3. Golden tests (L2)

Each golden test is a frozen input fixture with its published expected output. Fixtures live in
`tests/fixtures/` and each carries its source id.

| ID | Fixture | Expected | Source |
|---|---|---|---|
| G-01 | MOCON assumption set, film OTR 2.0 | 86 days | P06 |
| G-02 | MOCON assumption set, target 182 days | 0.96 cm³·m⁻²·day⁻¹ | P06 |
| G-03 | MOCON package OTR 0.0085 | 186 days | P06 |
| G-04 | Biscuit scenario (illustrative inputs) | 0.51 g·m⁻²·day⁻¹ | V-2 |
| G-05 | Gichau pouch case | 1 423 days | R03 |
| G-06 | Guava MAP, 1.00 kg, 10 °C | 4.97 / 2.91 %, 24 h | P02 |
| G-07 | Guava MAP, 1.00 kg, 25 °C | 5.11 / 2.86 %, 16 h | P02 |
| G-08 | Guava MAP, 0.90 kg, 10 °C | 4.95 / 3.05 %, 30 h | P02 |
| G-09 | Biodegradable polymer decision matrix | PLA top under three methods, PHB under TOPSIS | P03 |
| G-10 | Biobased polymer spec ranges, fruit | PLA 4.5395 | P01 |
| G-11 | BOPP cross-convention, 10 °C → 25 °C | ≈1 900 inside 1 500–2 000 | V-4b |

## 4. Integration tests (L3)

| ID | Test | Assertion | Requirement |
|---|---|---|---|
| I-01 | Full valid request | `R-01_OK`, schema complete | AC-1 |
| I-02 | Missing critical moisture | `R-02`, all five refusal fields | AC-2 |
| I-03 | Missing unit | `R-08` naming the field | AC-3 |
| I-04 | pH 22 | `R-07` with range and basis | AC-4 |
| I-05 | Respiring commodity with no respiration data | `R-03` with a remedy | AC-26 |
| I-06 | No candidate passes | `R-04` with nearest candidate and margin | AC-9 |
| I-07 | Only partial property rows | `R-05` naming rows and required conditions | AC-26 |
| I-08 | Contradictory WVTR ceiling and floor | `R-06` naming both | spec |
| I-09 | Two identical requests | byte-identical except `evaluated_at` | AC-18 |
| I-10 | Response contains no provenance-less value | schema assertion over all numeric fields | AC-16 |
| I-11 | Every number recomputable from `derivation` | property test over the response tree | AC-15 |
| I-12 | Grade-C-only candidate | excluded from constraint evaluation, reason reported | AC-20 |
| I-13 | Per-method ranks present on aggregated entries | schema assertion | AC-31 |
| I-14 | `survives_all_three` present and correct | constructed flip under CRITIC | AC-32 |
| I-15 | Trace payload round-trip | decode → verify `sig` → reproduce | AC-17 |
| I-16 | Network disabled | full pipeline including MAP solve | AC-23 |
| I-17 | Rounding: chain-rounding vs boundary-rounding | boundary rounding returns the correct value | AC-21 |
| I-18 | Latency under 2 s | measurement | AC-22 |
| I-19 | All four user profiles | four defined outcomes | AC-26 |

## 5. Data validation tests (L4)

Run on every ingestion. Any failure rejects the batch (`DATA_ACQUISITION.md` §6).

| ID | Test | Assertion |
|---|---|---|
| D-01 | Every `material_property` row has `source_id`, `method`, `grade`, `completeness`, `entered_by`, `entered_at` | zero nulls |
| D-02 | Every OTR/WVTR/CTR row has `temp_c`, `rh_pct`, `driving_force_basis` | zero nulls |
| D-03 | The `CHECK` constraint rejects a transmission row missing a condition | insertion raises |
| D-04 | Every `commodity_property` row has `basis`, and `estimate_model_id` when `basis = 'ESTIMATED'` | zero violations |
| D-05 | No `material_property` row's value differs from the source's printed value beyond the source's reported standard deviation | comparison against the extraction fixture |
| D-06 | Each extraction script's recorded source `sha256` matches the archived file | hash comparison |
| D-07 | Referential integrity: no orphan `source_id`, `material_id`, `commodity_id` | zero orphans |
| D-08 | The canonical-unit view returns every transmission row without conversion failure | zero errors |
| D-09 | No `physical_parameter` lacks a validity range where the source states one | zero violations |
| D-10 | All hash values in `05_REFERENCES/MANIFEST.json` match the files on disk | hash comparison |

## 6. Property tests (L5, nightly)

Invariants that must hold over randomly generated valid inputs. These catch errors that fixed golden
cases miss.

| ID | Invariant |
|---|---|
| P-01 | Required WVTR is monotonically decreasing in shelf life and in area |
| P-02 | Required WVTR is monotonically increasing in allowable gain |
| P-03 | The oxygen-limited and moisture-limited calculations never both report as binding without the other being reported alongside |
| P-04 | `TR_req` computed from Eq. 12 always equals `CTR_req / OTR_req` computed from Eqs. 10–11 |
| P-05 | MAP equilibrium is a fixed point of the mass balance: substituting the equilibrium back into Eqs. 7–8 gives zero rates |
| P-06 | Resistance shares always sum to 1.0 within 1e-9 |
| P-07 | No response contains a numeric value lacking a provenance entry, for any valid request |
| P-08 | Determinism: identical requests produce identical responses over 100 iterations |
| P-09 | Round-trip: any value the system returns can be fed back as an override and produces the same requirement |
| P-10 | Refusal completeness: every generated refusal has all five contract fields populated with non-empty content |

**P-10 is the one most likely to find real defects.** It is easy to write a refusal path that omits
`partial_results` in one branch; the property test finds it.

## 7. Regression tests (L6)

Every defect closed adds a test that failed before the fix. Two are already specified:

| ID | Regression | Origin |
|---|---|---|
| R-01 | A transmission value compared across differing condition sets without the warning | The 4.2× discrepancy, `UNITS_AND_CONVENTIONS.md` §5 |
| R-02 | The MAP target composition returned in place of the prediction | The CO₂ shortfall in the reference case |

## 8. Coverage requirements

| Area | Requirement | Reason |
|---|---|---|
| Every formula in `PHYSICS_SPEC.md` | at least one unit test and one golden test | These are the product |
| Every step in `SELECTION_ALGORITHM_SPEC.md` §2–§7 | at least one test | Each step can change the answer |
| Every refusal state `R-02` … `R-09` | at least one integration test | A refusal path that is never exercised is a refusal path that is broken |
| Every warning code | at least one test that raises it | Same |
| Every `CHECK` constraint | a test that attempts the violating insert | A constraint that has never rejected anything may not be wired up |
| Every validation target V-1 … V-9 | an executable test asserting the expected value | The point of the plan |

**Line coverage is not a target.** Branch behaviour of the refusal and warning paths is, because those
are the paths that carry the project's actual claim.

## 9. Test data discipline

| Rule | Detail |
|---|---|
| Fixtures carry provenance | Every fixture file names its source id and locator |
| No fixture uses an unsourced value | A fixture with an illustrative input says so in its filename or header |
| Expected values are transcribed, not computed | A golden expectation copied from running the code proves nothing |
| Tolerances are fixed in `VALIDATION_PLAN.md` before the test exists | Prevents widening a tolerance after a failure |
| No fixture contains a real film measurement from this project | There are none; implying otherwise would be a fabrication |

## 10. Gate

The release gate is a single command that runs L1, L2, L3, L4 and L6, and passes only if:

1. every validation target V-1 … V-9 passes at its stated tolerance;
2. every must-level acceptance criterion AC-1 … AC-21 and AC-26 passes;
3. every prohibited-output test AC-27 … AC-32 passes (i.e. the prohibited output is not produced);
4. every `CHECK` constraint rejects its violating insert;
5. `05_REFERENCES/MANIFEST.json` hashes match disk.
