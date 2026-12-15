# Validation Plan (SIH26236)

**The honesty statement first:** validation in this project is **arithmetic reproduction of published
results**. No film was measured and no package was stored. Every target below is a value that exists in
an archived source and must be reproduced by the implementation. What that proves is that the
implementation of the relationships is correct; what it does not prove is that any particular packaged
product will behave as predicted (`FEASIBILITY_AND_LIMITS.md` L-8).

Seven targets have exact expected values. Two have ranges because the source itself reports ranges.

---

## Summary

| ID | Relationship | Expected | Source | Status |
|---|---|---|---|---|
| V-1 | Oxygen-limited shelf life and its inverse | 86 days · 0.96 cm³·m⁻²·day⁻¹ · 186 days | `P06` | exact |
| V-2 | Moisture-limited requirement | 0.5085 → **0.51** g·m⁻²·day⁻¹ | mass balance; inputs illustrative | exact arithmetic |
| V-3 | Time to critical moisture (Heiss–Eichner) | **1 423 days** at 25 °C; 2–3× shorter at 35 °C | `R03` | exact / range |
| V-4 | Temperature correction and unit convention | factors **3.08 / 2.91 / 3.05** per 15 K; BOPP **617** → ≈**1 900** cm³·m⁻²·day⁻¹ | `P02` + vendor cross-check | exact / range |
| V-5 | MAP transmission-requirement consistency | **TR_req = 3.846**, **RQ_eq = 0.954** | `P02` Table 1 vs Eqs. 10–12 | derived here, exact |
| V-6 | MAP equilibrium and equilibrium time | **4.97 / 2.91 %** predicted vs **5.20 / 3.34 %** measured; **24 h** vs **26 h** | `P02` Table 4 | exact |
| V-7 | MCDM ranking and aggregation | PLA first under WSM/WPM/WASPAS; PHB first under TOPSIS; **PLA first after DoM** | `P03` Tables 5, §4.2 | exact |
| V-8 | Most critical criterion | **WVPR**, criticality degree **14.1 %**; SCC order WVPR > cost > EB > TS > OPR > MT > TM | `P03` §4.3, Table 9 | exact |
| V-9 | Rule-based normalized score | PLA **4.5395** (fruit) · **4.0395** (dry food) · **3.7564** (dairy) | `P01` Table 1 | exact |

---

## V-1 — Oxygen-limited shelf life, three cases

**Source:** `P06_AMETEK_MOCON` TN-PPS-5010, Examples 1–3. Assumptions: 30 g product, 75 mg·kg⁻¹ oxygen
tolerance, 437 cm² permeable area, permeation the sole ingress route, product consumes ingressed O₂
immediately.

| Case | Inputs | Expected | Tolerance |
|---|---|---|---|
| V-1a | film OTR 2.0 cm³·m⁻²·day⁻¹ at 100 % O₂, area 0.0437 m² | package OTR **0.0183** cm³·package⁻¹·day⁻¹; shelf life **86 days** | ±0.5 day |
| V-1b | target shelf life 182 days | package allowance **0.0087**; film **0.20** at air basis; **0.96** cm³·m⁻²·day⁻¹ at 100 % O₂ | ±0.01 |
| V-1c | measured package OTR 0.0085 cm³·package⁻¹·day⁻¹ | **186 days** | ±0.5 day |

**Also asserted:** the mass-to-volume conversion. 2.25 mg O₂ → 1.58 cm³ at STP via
`22 414 cm³·mol⁻¹` and `31.998 g·mol⁻¹`. Computed independently, this gives 1.576 cm³; the source quotes
1.58. Both must be reproducible to 3 significant figures.

## V-2 — Moisture-limited requirement

**Formula:** `required_WVTR = m · (X_c − X_i) / (A · t)` (`PHYSICS_SPEC.md` §2.2).

**Inputs (illustrative — see `OPEN_QUESTIONS.md` Q-03):** m = 200 g, `X_i` = 0.02, `X_c` = 0.04,
A = 0.0437 m², t = 180 days.

| Step | Expected |
|---|---|
| allowable gain | **4.0 g** exactly |
| required WVTR | **0.5085** g·m⁻²·day⁻¹ at full precision |
| returned (2 s.f.) | **0.51 g·m⁻²·day⁻¹** |

**Assertion:** the returned value equals the full-precision value rounded half-up at the response
boundary, and the rationale returns the unrounded figure (`UNITS_AND_CONVENTIONS.md` §7).

**What this target does *not* validate:** it does not validate the critical moisture content, because
those inputs have no source. It validates the relationship and the rounding policy. Stated here so the
distinction is not blurred.

## V-3 — Time to critical moisture content (Heiss–Eichner)

**Source:** `R03_Gichau_2020`. Product: amaranth–sorghum complementary food. Critical moisture
**7.5 %** at a_w 0.6. Initial moisture 5 g/100 g. Package: 110 µm aluminium pouch. Assumed fill
0.250 kg.

| Quantity | Expected | Tolerance |
|---|---|---|
| shelf life at 25 °C | **1 423 days** | ±1 day |
| shelf life at 35 °C | 2–3× shorter than at 25 °C | inside the range |
| critical moisture at a_w 0.6 | **7.5 %** | exact as stated |
| BET monolayer moisture, 25–35 °C | **2.875–3.146** g/100 g | within the stated range |
| GAB monolayer moisture, 25–35 °C | **2.903–3.236** g/100 g | within the stated range |
| net isosteric heat, 2–8 g/100 g | **2.6–16.1 kJ·mol⁻¹** | within the stated range |

**Blocking condition:** the exact printed grouping of the model's denominator must be confirmed against
the source before this target can be asserted as equality (`OPEN_QUESTIONS.md` Q-01). Until then it is
asserted as a direction check — the model must produce a shelf life that shortens by a factor in
2–3 for a 10 K rise — and this is labelled as a partial validation.

**Also asserted:** each sorption model is refused when applied outside its stated a_w applicability range
(BET < 0.43, Smith > 0.6, GAB < 0.95, Oswin < 0.98, Caurie < 0.98, Kühn < 0.75) — this is `R-09`.

## V-4 — Temperature correction and the unit convention

### V-4a — Temperature factors from the source's own paired data

`P02_Mangaraj_2014` Table 3, OTR in `cm³·m⁻²·h⁻¹·ΔC⁻¹` at 10 °C (90 % RH) and 25 °C (70 % RH):

| Polymer | 10 °C | 25 °C | Expected factor | Tolerance |
|---|---|---|---|---|
| BOPP | 25.7 | 79.1 | **3.08** | ±0.02 |
| PVC | 650.9 | 1 894.3 | **2.91** | ±0.02 |
| LDPE | 164.7 | 502.7 | **3.05** | ±0.02 |

**Assertion:** the fitted `E_a` for each polymer and gas reproduces its factor, and the three factors
agree within 6 % — which supports, but does not justify, a shared activation energy. The test asserts the
per-polymer fit; the agreement is reported, not asserted.

Same computation for CTR: BOPP 87.2 → 368.7 (factor **4.23**), PVC 3 968.8 → 11 992.6 (**3.02**),
LDPE 912.3 → 2 930.9 (**3.21**). **Note the O₂ and CO₂ factors differ for BOPP** (3.08 vs 4.23), which
is why `PHYSICS_SPEC.md` §3.2 forbids sharing an activation energy between gases without a measured pair
for each.

### V-4b — Cross-convention check against an independent source

The only target that validates the unit conversion against a source from a different study.

| Step | Expected |
|---|---|
| BOPP OTR at 10 °C in `ΔC` units | **25.7** |
| convert to `cm³·m⁻²·day⁻¹·ΔC⁻¹` | 25.7 × 24 = **616.8** |
| at 100 % O₂ basis | **616.8 cm³·m⁻²·day⁻¹** |
| at air basis (× 0.209) | **128.9** |
| extrapolate to 25 °C using V-4a's own factor (3.08) | ≈ **1 900 cm³·m⁻²·day⁻¹** |
| independent vendor range for BOPP | **1 500–2 000** |

**Assertion:** the extrapolated value falls inside the vendor range. This is a genuine external check:
the conversion factor, the 24× time base and the temperature correction are all validated at once by a
figure that came from a supplier's datasheet rather than from either study.

## V-5 — MAP transmission-requirement consistency

**Derivation performed for this project, from the source's own design table.**

`P02_Mangaraj_2014` Table 1, W_p = 0.90 kg at 10 °C: `OTR_req = 587.4`, `CTR_req = 2259.4`
(`cm³·m⁻²·h⁻¹·ΔC⁻¹`); `A_p = 0.0722 m²`; `Y^a = 0.21`, `Z^a = 0.0003`, `Y^eq = 0.05`, `Z^eq = 0.04`.

| Check | Computation | Expected |
|---|---|---|
| ratio implied by the two requirements | 2259.4 / 587.4 | **3.846** |
| implied `RQ_eq` from Eq. 12 | 3.846 × (0.04 − 0.0003) / (0.21 − 0.05) | **0.954** |
| implied `R_O2^eq` from Eq. 10 | 587.4 × 0.0722 × 0.16 / 0.90 | **7.54 cm³·kg⁻¹·h⁻¹** |
| implied `R_CO2^eq` from Eq. 11 | 2259.4 × 0.0722 × 0.0397 / 0.90 | **7.19 cm³·kg⁻¹·h⁻¹** |
| inside the source's measured respiration range (2.3–14.5)? | — | **yes** |

**Why this matters:** it is the only check that validates the equation *set* rather than a single
equation. Four equations (10, 11, 12 and the RQ definition) must all be implemented consistently for the
supplied table values to imply respiration rates that physically exist. An implementation with a
misplaced `A_p` or a swapped `Y`/`Z` will not reproduce these four numbers together.

**Assertion:** all four values, each within ±0.5 %.

## V-6 — MAP equilibrium and equilibrium time

`P02_Mangaraj_2014` Table 4, fill weight 1.00 kg, V_f = 618 ml, target 5 % O₂ / 4 % CO₂.

| Temperature | Model predicted Y_eq O₂ | Measured Y_eq O₂ | Model predicted Z_eq CO₂ | Measured Z_eq CO₂ | Predicted t_eq | Measured t_eq |
|---|---|---|---|---|---|---|
| 10 °C | **4.97 %** | **5.20 %** | **2.91 %** | **3.34 %** | **24 h** | **26 h** |
| 15 °C | **4.86 %** | **5.13 %** | **2.97 %** | **3.45 %** | **22 h** | **24 h** |
| 20 °C | **4.82 %** | **5.00 %** | **2.93 %** | **3.39 %** | **18 h** | **20 h** |
| 25 °C | **5.11 %** | **5.27 %** | **2.86 %** | **3.27 %** | **16 h** | **16 h** |

**Assertions:**

1. The solver reproduces the **predicted** column within ±0.05 percentage points — this validates the
   implementation against the published model.
2. The solver's predictions relate to the **measured** column within the same tolerance — this
   validates the model against reality, which is the stronger statement and the one worth showing.
3. **The CO₂ target (4 %) is not reached by either the model or the measurement.** The implementation
   must report the predicted value, not the target. Asserted as a behavioural test, not only a numerical
   one: a response containing `"co2": 4.0` where the predicted equilibrium is 2.91 fails.
4. Fill-weight sensitivity: the same case at 0.90 kg (V_f = 740 ml) gives predicted Y_eq 4.95 %,
   Z_eq 3.05 %, t_eq 30 h (measured 34 h). Asserted, because it tests that `V_f` and `W_p` enter
   correctly rather than cancelling.

**Additional target from Table 1:** the `W_p : A_p` design ratio must fall in **12.47–15.23** for the
0.90–1.10 kg fill range at `A_p` = 0.0722 m². Check: 0.90/0.0722 = **12.47**, 1.10/0.0722 = **15.24**.

## V-7 — MCDM ranking and DoM aggregation

**Source:** `P03_Mahajan_2023`, Table 5 and §4.2. Alternatives: PLA, PBS, PBAT, PCL, PHB.

| Method | Expected top-ranked |
|---|---|
| WSM | **PLA** |
| WPM | **PLA** |
| WASPAS | **PLA** |
| TOPSIS | **PHB** (PLA not first) |
| DoM aggregate | **PLA** |

**Assertions:**

1. The per-method top ranks match, including **TOPSIS dissenting**.
2. The aggregated DoM order matches the source's.
3. The response exposes the per-method ranks, so the dissent is visible
   (`API_CONTRACT.md` §7). A response that reports only the aggregate fails.

**Caveat carried:** the source's Table 2 (normalization per technique) must be transcribed verbatim from
the PDF before the numeric scores can be asserted (`OPEN_QUESTIONS.md` Q-05). Until then V-7 asserts
**ranks and ordering**, which is the comparison that matters, and not the raw scores.

## V-8 — Most critical criterion

`P03_Mahajan_2023` §4.3 and Table 9.

| Quantity | Expected |
|---|---|
| most critical criterion | **WVPR** |
| criticality degree | **14.1 %** weight reduction flips the top pick from PLA to **PHB** |
| SCC order | **WVPR > cost > elongation at break > tensile strength > OPR > melting temperature > tensile modulus** |

**Assertion:** the computed criticality degree is 14.1 % ±0.1, and the SCC ordering matches. This is the
most demanding numerical target in the plan because it depends on the normalized decision matrix, the
weights and the WSM performance values all being right simultaneously.

## V-9 — Rule-based normalized score

**Source:** `P01_Sanyang_Sapuan_2015`, Equations 1–4 and Table 1. Score per attribute is
`(value − min_spec) / (max_spec − min_spec)`, summed across attributes.

| Application | Expected PLA total |
|---|---|
| Fruit packaging | **4.5395** |
| Dry food packaging | **4.0395** |
| Dairy products | **3.7564** |
| Food service wares | **3.7564** |

**Assertion:** with the source's specification ranges, the computed totals match to 4 decimal places.
This validates the scoring relationship independently of the MCDM methods, and it is the check that
proves the two selection approaches in this folder are implementations of real published methods rather
than one method described twice.

---

## How validation runs

| Aspect | Rule |
|---|---|
| Form | Executable tests, not manual checks. `VALIDATION_PLAN` is the specification; `TEST_PLAN.md` maps it to test cases. |
| Gate | A data-ingestion batch is rejected if any target fails after ingestion (`DATA_ACQUISITION.md` §6, gate 5). |
| Reporting | Each run reports the expected value, the computed value, the absolute and relative difference, and pass/fail. |
| Tolerance policy | Exact where the arithmetic is exact (V-1, V-2, V-5, V-6, V-9); ±0.5 % where the source's own rounding intervenes (V-4, V-8) |
| Failure policy | A failing target blocks the release. It is never resolved by widening the tolerance — the tolerance is fixed in this document in advance, precisely so that it cannot be adjusted after seeing a result. |
| Change policy | Adding, removing or re-scoping a target requires an edit to this document first, then the test. |

## What this plan cannot establish

| Not established | Why | Where stated |
|---|---|---|
| That a recommended structure performs in service | No physical testing | L-8 |
| That the property values match the specific film a user will buy | Values are generic-grade published measurements | L-1, L-9 |
| Behaviour under humidity conditions not in the archived data | Humidity dependence not modelled | L-2 |
| Behaviour of high-barrier structures with defects | Pinholes not modelled | L-5 |
| That a commodity's critical moisture content is correct | It is whatever its source says; V-2 does not validate the input | V-2 note, Q-03 |

Stating these is not a weakness in the plan. It is the reason the plan can be trusted for what it does
cover.
