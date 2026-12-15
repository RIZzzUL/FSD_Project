# ADR 0005 — Units and test conditions travel with every value

**Status:** accepted · 2026-09-25

## Context

This decision has a specific, measured justification rather than a general principle behind it.

Two credible published values for **LDPE at 40 µm**:

| Source | Value | Conditions | Basis |
|---|---|---|---|
| `P02_Mangaraj_2014` Table 3 (ASTM E96) | 11.67 g·m⁻²·day⁻¹ | 38 °C, 90 % RH | measured at those conditions |
| `R04_PNNL-26070` Table 4.3, for 40 µm | 0.112 / 0.040 = 2.80 g·m⁻²·day⁻¹ | 25 °C, "1 atm" | permeability, thickness-normalised |

**Face-value disagreement: 4.2×.** Given that a moisture-limited requirement for a dry product produces
numbers in exactly this range (the worked example gives 0.51 g·m⁻²·day⁻¹), a system that compares such
values without their conditions would recommend a film four times too permeable, or wrongly eliminate a
film that would work.

The disagreement decomposes almost entirely into conditions: about 1.9× from the driving force
(saturated vapour at 25 °C versus 90 % RH at 38 °C) and about 2.2× from the temperature activation of
permeation over 13 K — a Q₁₀ near 1.9, ordinary for moisture in polyolefins. Full arithmetic in
`UNITS_AND_CONVENTIONS.md` §5.

Corroborating instance, recorded by the source itself: `R04_PNNL-26070` notes that two of its own tables
disagree by about a factor of two for PVC, and attributes it to different temperatures and possible
material variation. Two tables in one document.

There is also a live convention clash. `P02_Mangaraj_2014` reports OTR and CTR in
`cm³·m⁻²·h⁻¹·ΔC⁻¹`, per unit volume-fraction difference. Test standards and datasheets report OTR at a
100 % O₂ driving force in `cm³·m⁻²·day⁻¹`. Both are "OTR". The conversion between them, verified in
`UNITS_AND_CONVENTIONS.md` §4, is a factor of 0.209 with a 24× time-base change: the same physical film
appears as 25.7 in one convention and 129 in the other for an air driving force, and 617 on a pure-O₂
basis.

## Decision

1. **Every transmission-rate row stores `temp_c`, `rh_pct` and `driving_force_basis`.** Enforced by SQL
   `CHECK` constraint (`DATA_MODEL.md` §2, ADR/0002).
2. **Canonical units are defined in `UNITS_AND_CONVENTIONS.md` §2**, and the source's own unit string is
   preserved verbatim alongside the value so nothing is lost in conversion.
3. **One converter module is the only permitted path between conventions.** No ad-hoc multiplication by
   0.209 or 24 anywhere else in the code.
4. **Any comparison across differing condition sets raises `W-CROSS-CONDITION-COMPARISON`** and labels
   the margin *indicative* (`API_CONTRACT.md` §7).
5. **A stored parameter carries a validity range**, and use outside it raises `R-09`
   (`ERROR_AND_REFUSAL_SPEC.md` §4).
6. **The units policy is versioned, and its version is embedded in the traceability payload**
   (`TRACEABILITY_SPEC.md` §2), so a payload that decodes into different numbers is detectable.

## Consequences

**Good**

- The demonstrated 4.2× error class is structurally impossible, because a value without conditions
  cannot be inserted.
- Values from the two conventions can be used together, which is what makes the archived MAP study's
  values comparable with datasheet values at all — without the converter the entire MAP dataset would be
  unusable alongside the rest.
- The converter produces a checkable prediction: BOPP's measured 25.7 at 10 °C converts to 617 on a
  pure-O₂ basis, and extrapolating 15 K by its own measured pair gives ≈1 900, which falls inside an
  independent vendor range of 1 500–2 000 for BOPP (`VALIDATION_PLAN.md` V-4b). The unit conversion is
  therefore validated against a source that was never part of the same study.
- The cross-condition warning turns a hidden approximation into a visible one, which is the difference
  between a defined error and an undefined one.

**Bad**

- More columns, and data entry requires reading the source's conditions section rather than its table
  header alone.
- Some otherwise useful values cannot be entered as record-of-truth values because their source omits
  conditions; they enter as `CROSS_CHECK_ONLY`. This is a real loss of usable-looking data, deliberately
  accepted.
- The converter is a single point of failure and must be unit-tested directly (`TEST_PLAN.md` T-07).

## Alternatives rejected

| Alternative | Why rejected |
|---|---|
| Normalise all values to a single condition set at ingestion | Requires a temperature and humidity model that does not exist in the evidence (limit L-2); would fabricate precisely the interpolations the provenance policy prohibits |
| Store values as free text as published | Not comparable or queryable; would push unit parsing into the calculation path |
| Keep units in the field name (e.g. `otr_10c_90rh`) | Unbounded naming; new conditions would require schema changes |
| Trust a single convention and convert sources once, by hand | The conversion is exactly where errors occur and cannot be reviewed if it is not in code |

## Evidence

- `UNITS_AND_CONVENTIONS.md` — the normative specification, including §4 (conversion) and §5 (the 4.2×
  demonstration with arithmetic).
- `R04_PNNL-26070` — the units discussion, the conversion factors, the internal table disagreement, and
  the statement that MVTR in `g·m⁻²·day⁻¹` carries no pressure reference.
- `P02_Mangaraj_2014` Table 3 — the two-condition OTR and CTR columns in `ΔC` units.
- `VALIDATION_PLAN.md` V-4a (temperature factors) and V-4b (the cross-convention check).
