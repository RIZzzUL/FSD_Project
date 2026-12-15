# Requirements Register (SIH26236)

**34 numbered requirements:** 20 functional (FR) and 14 non-functional (NFR).

**Convention:** each requirement is testable and names where it is satisfied and how it is checked.
`AC-n` refers to `03_QUALITY/ACCEPTANCE_CRITERIA.md`. `V-n` refers to reproduction targets in
`03_QUALITY/VALIDATION_PLAN.md`.

**Priority:** M = must have for the first release · S = should have · C = could have.

---

## 1. Functional requirements

### Input handling

| ID | Pri | Requirement | Satisfied in | Checked by |
|---|---|---|---|---|
| FR-01 | M | The system shall accept the ten input parameters named in the problem statement and no others as required fields. | `API_CONTRACT.md` §4 | AC-1 |
| FR-02 | M | Every input shall carry an explicit unit; a bare number without a unit shall be rejected. | `UNITS_AND_CONVENTIONS.md` §2 | AC-3 |
| FR-03 | M | The system shall validate each input against a physically plausible range and reject out-of-range values with the range stated. | `DATA_MODEL.md` §4 | AC-4 |
| FR-04 | M | When a required input is absent, the system shall return a refusal naming that input, not a default. | `ERROR_AND_REFUSAL_SPEC.md` §3 | AC-2 |

### Requirement derivation

| ID | Pri | Requirement | Satisfied in | Checked by |
|---|---|---|---|---|
| FR-05 | M | The system shall compute the required WVTR from allowable moisture gain, permeable area and target shelf life. | `PHYSICS_SPEC.md` §2.2 | V-2, AC-5 |
| FR-06 | M | The system shall compute the oxygen-limited shelf life and its inverse (required film OTR) using the correlation in the archived metrology note. | `PHYSICS_SPEC.md` §2.1 | V-1, AC-5 |
| FR-07 | M | The system shall correct film gas transmission for temperature by the Arrhenius relation, using an activation energy that is a stored, sourced parameter. | `PHYSICS_SPEC.md` §3.2 | AC-6 |
| FR-08 | M | The system shall determine which failure mode binds (moisture gain, moisture loss, oxygen uptake) and report it as the binding constraint. | `SELECTION_ALGORITHM_SPEC.md` §2.4 | AC-7 |
| FR-09 | M | The system shall compute the required OTR:CTR ratio and the CO₂ transmission requirement for MAP cases. | `PHYSICS_SPEC.md` §3.3 | AC-8 |

### Material selection

| ID | Pri | Requirement | Satisfied in | Checked by |
|---|---|---|---|---|
| FR-10 | M | The system shall filter candidate materials by hard constraints before ranking, and shall report the materials eliminated and the constraint each failed. | `SELECTION_ALGORITHM_SPEC.md` §2 | AC-9 |
| FR-11 | M | The system shall rank surviving candidates using WSM, WPM, WASPAS and TOPSIS, and shall aggregate the four rankings by degree of membership. | `SELECTION_ALGORITHM_SPEC.md` §3 | V-7, AC-10 |
| FR-12 | M | The system shall compute and report the most critical criterion and its criticality degree. | `SELECTION_ALGORITHM_SPEC.md` §6 | V-8, AC-11 |
| FR-13 | M | The system shall support benefit and non-beneficial criteria, with cost treated as non-beneficial. | `SELECTION_ALGORITHM_SPEC.md` §3.1 | AC-12 |
| FR-14 | S | The system shall re-run the ranking under at least three weighting schemes (equal-to-primary, entropy, CRITIC) and report whether the top pick survives. | `SELECTION_ALGORITHM_SPEC.md` §5 | V-8 |

### Structure and produce

| ID | Pri | Requirement | Satisfied in | Checked by |
|---|---|---|---|---|
| FR-15 | M | The system shall assemble a laminate structure from layers and report the thickness of each layer. | `SELECTION_ALGORITHM_SPEC.md` §7 | AC-13 |
| FR-16 | M | For respiring commodities, the system shall solve the passive-MAP mass balance for O₂ and CO₂ and report both the target composition and the predicted equilibrium actually reached. | `PHYSICS_SPEC.md` §3.3 | V-6, AC-14 |
| FR-17 | M | For respiring commodities, the system shall report the predicted time to reach equilibrium. | `PHYSICS_SPEC.md` §3.3 | V-6 |

### Output contract

| ID | Pri | Requirement | Satisfied in | Checked by |
|---|---|---|---|---|
| FR-18 | M | Every recommendation shall include a structured rationale: the requirement, the binding constraint, the criteria used, the eliminated candidates, and the provenance of every property value used. | `API_CONTRACT.md` §6 | AC-15 |
| FR-19 | M | Every property value returned shall carry value, unit, test method, source identifier, the conditions it was measured at, and a completeness flag. | `PROVENANCE_POLICY.md` §5 | AC-16 |
| FR-20 | S | The system shall emit a traceability payload for a recommendation that can be encoded in a QR code and decoded without the application. | `TRACEABILITY_SPEC.md` §2 | AC-17 |

## 2. Non-functional requirements

| ID | Pri | Requirement | Rationale | Checked by |
|---|---|---|---|---|
| NFR-01 | M | Determinism: identical inputs and identical database state shall produce byte-identical output. | An unauditable recommendation cannot be defended or re-run | AC-18 |
| NFR-02 | M | Reproducibility: every returned number shall be recomputable by hand from the formula and the inputs shown in the rationale. | This is the project's differentiator; a number the user cannot check is a number they must trust | AC-15 |
| NFR-03 | M | No component of the decision path shall call a language model. | NFR-01 and NFR-02 both fail otherwise | AC-18, code review |
| NFR-04 | M | No property value shall enter the database without a source and a test method. | `PROVENANCE_POLICY.md` §4 | AC-16, data validation test |
| NFR-05 | M | Every property value shall be stored with the conditions it was measured at (temperature, RH or driving force). | `UNITS_AND_CONVENTIONS.md` §5 shows a 4× cross-source discrepancy that only conditions explain | AC-19 |
| NFR-06 | M | The system shall import no value from a secondary or vendor source as a record-of-truth value; such values may be stored only as cross-checks with a distinct grade. | Vendor ranges and approximation tables are not measurement certificates | AC-20 |
| NFR-07 | M | Numerical results shall be computed in double precision and rounded only at the response boundary, with the rounding rule stated. | Repeated rounding through a multi-step calculation accumulates error | AC-21 |
| NFR-08 | M | Every refusal shall name the missing or unusable item and state what would make the request answerable. | The PS's users are the ones least able to infer it | AC-2 |
| NFR-09 | M | Units shall be explicit on every input and output; no implicit unit convention shall exist anywhere in the interface. | The single largest class of error in this domain | AC-3 |
| NFR-10 | S | The API shall respond within 2 seconds for a single recommendation against a warm database. | The MAP equilibrium solve is the only potentially slow step | AC-22 |
| NFR-11 | S | The system shall run without network access once the databases are populated. | The PS's users include farmers and small units with unreliable connectivity | AC-23 |
| NFR-12 | S | The data layer shall record, for every property value, who entered it and when. | Enables correction of a bad value without invalidating unrelated values | AC-19 |
| NFR-13 | C | The system shall expose a completeness score for the food-property table per commodity. | Lets a user see how far the record they are relying on can be trusted | AC-24 |
| NFR-14 | C | The system shall be deployable entirely within the institution or on a single machine. | Data-sovereignty and demonstration robustness | AC-25 |

## 3. Constraints

| ID | Constraint | Source |
|---|---|---|
| C-01 | The named technologies are Python, Flutter, machine learning and a database system. | PS text |
| C-02 | The deliverable must function as a decision-support tool, not an ordering or procurement system. | PS text |
| C-03 | No accuracy metric is required. | Absence in PS text — recorded rather than assumed |
| C-04 | The solution may be a web or mobile application. | PS text |

## 4. Deliberate omissions

Requirements that a reader might expect and that are **not** present, with reasons:

| Not a requirement | Reason |
|---|---|
| Store or manage supplier prices as a live feed | Unverifiable and unstable; cost enters as a manual-entry value with a date |
| Certify food-contact compliance | Requires migration testing and jurisdiction-specific data |
| Perform life-cycle assessment | Needs inventory data not held; declared not implemented in `00_COVERAGE_MATRIX.md` §H |
| Train a model to output a material name | That inverts the design: the requirement is computed, and machine learning may only estimate parameters *behind* the deterministic core (`ADR/0001`, `ADR/0007`) |
| Support image upload as the commodity input | Not asked for; a classification error would silently corrupt every downstream number |

## 5. Count check

Functional: FR-01 … FR-20 = **20**.
Non-functional: NFR-01 … NFR-14 = **14**.
Constraints: C-01 … C-04 (context, not counted).
Total scored requirements: **34**.
