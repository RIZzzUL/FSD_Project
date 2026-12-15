# SIH26236 — Technical Documentation Set

**What this is:** the complete technical fundamentals for the SIH26236 deliverable — an intelligent
packaging-material recommendation system. Requirements, design, specifications, quality plan, source
evidence and the technical deck content

**What this is not:** a UI, UX or visual-design deliverable. Those are owned by teammates. The only
interface between the two halves is `02_ENGINEERING/API_CONTRACT.md`.

**Status:** complete draft, built 2026-09-25. Every number in this folder is either (a) reproduced from
an archived source PDF, (b) computed from a formula in an archived source, or (c) explicitly marked as
illustrative. Nothing is estimated and presented as measured. Update Readme

---

## 1. Provenance of the problem statement!

The problem-statement text this folder is built against was **supplied by the team on 2026-09-25**.
No portal URL, retrieval timestamp or content hash was provided with it. SIH new. SIH again. Readme

Consequences, recorded rather than hidden:

- The text is treated as **PROVISIONAL**.
- Its **sponsoring organisation, theme, evaluation criteria, licensing constraints and submission rules
  are unknown** — the supplied text contains no such sections.
- The **title is not confirmed by the supplied text**. The supplied text has three labelled sections:
  Background, Description, Expected Solution. The identifier SIH26236 is team-supplied.
- If the portal text differs, `01_PRODUCT/PRD_TECHNICAL.md` §1 must be replaced and
  `01_PRODUCT/REQUIREMENTS_TRACEABILITY.md` re-checked.

The supplied text is reproduced **verbatim** in `01_PRODUCT/PRD_TECHNICAL.md` §1 and nowhere else, so
there is exactly one copy to replace.

## 2. Evidence policy

Full rules: `02_ENGINEERING/PROVENANCE_POLICY.md`. The short form:

1. **No number appears without a source and a test method.** Every material property carries the
   method it was measured by (ASTM D3985, F1249, E96, D1434, F88, D1003, D2457, D374, ISO 15105) or it
   does not enter the database.
2. **No value is comparable without its driving force.** OTR and WVTR are meaningless without
   temperature and relative humidity. This folder demonstrates the failure with arithmetic in
   `02_ENGINEERING/UNITS_AND_CONVENTIONS.md` §5.
3. **No fabricated data.** No synthetic property values, no interpolated numbers presented as
   measured, no accuracy figures for a system that has not been built.
4. **Refusal over guessing.** When inputs are insufficient to justify a recommendation, the system
   returns a refusal with the missing item named. Spec: `02_ENGINEERING/ERROR_AND_REFUSAL_SPEC.md`.
5. **Illustrative inputs are labelled as illustrative.** Where a worked example needs a product
   parameter that no archived source provides, the example says so and is listed in
   `04_RESEARCH/OPEN_QUESTIONS.md` — see Q-03 and the moisture example in `PHYSICS_SPEC.md` §2.2.
6. **Validation is arithmetic reproduction, not physical testing.** Nine targets, each with an expected
   value, in `03_QUALITY/VALIDATION_PLAN.md`. No film was measured.

## 3. Ownership boundary

| Owned here (technical) | Owned by teammates (design) |
|---|---|
| Requirements, architecture, data model, algorithms, API contract, tests, validation, evidence | UI layout, UX flows, visual design, component library, frontend implementation, colour and typography, assets |

The handover artifact is `02_ENGINEERING/API_CONTRACT.md`: it defines the request and response data,
including the structured rationale the interface needs in order to explain a recommendation — and
defines nothing about how that is presented. 3D

## 4. How to read this folder

Read in this order:

1. `00_COVERAGE_MATRIX.md` — every element of the problem statement, mapped to the document that
   handles it. Start here to verify nothing is missing.
2. `01_PRODUCT/PRD_TECHNICAL.md` — what is being built and why, with the problem statement verbatim.
3. `02_ENGINEERING/ARCHITECTURE.md` and `TRD.md` — how it is built.
4. `02_ENGINEERING/PHYSICS_SPEC.md` and `SELECTION_ALGORITHM_SPEC.md` — the actual mathematics, with
   worked examples that reproduce published numbers.
5. `03_QUALITY/VALIDATION_PLAN.md` — the reproductions that prove the implementation is right.
6. `04_RESEARCH/SOURCE_LIBRARY.md` — the graded evidence behind every value.
7. `06_DECK/TECHNICAL_DECK_CONTENT.md` — the technical content for the presentation.

## 5. Status of each document

| Document | Phase | Status |
|---|---|---|
| `00_COVERAGE_MATRIX.md` | index | complete — 37 problem-statement elements mapped |
| `GLOSSARY.md` | index | complete — 62 terms |
| `01_PRODUCT/PRD_TECHNICAL.md` | product | complete — problem statement verbatim in §1 |
| `01_PRODUCT/REQUIREMENTS.md` | product | complete — 34 numbered requirements |
| `01_PRODUCT/REQUIREMENTS_TRACEABILITY.md` | product | complete |
| `01_PRODUCT/FEASIBILITY_AND_LIMITS.md` | product | complete — 9 limits stated |
| `01_PRODUCT/ROADMAP_AND_BACKLOG.md` | product | complete |
| `02_ENGINEERING/TRD.md` | engineering | complete |
| `02_ENGINEERING/ARCHITECTURE.md` | engineering | complete |
| `02_ENGINEERING/DATA_MODEL.md` | engineering | complete |
| `02_ENGINEERING/DATA_ACQUISITION.md` | engineering | complete |
| `02_ENGINEERING/UNITS_AND_CONVENTIONS.md` | engineering | complete — §5 is a worked cross-source discrepancy |
| `02_ENGINEERING/PHYSICS_SPEC.md` | engineering | complete — 5 relationships, 3 reproduced |
| `02_ENGINEERING/SELECTION_ALGORITHM_SPEC.md` | engineering | complete — 4 MCDM methods + sensitivity |
| `02_ENGINEERING/COST_AND_SUSTAINABILITY_SPEC.md` | engineering | complete |
| `02_ENGINEERING/TRACEABILITY_SPEC.md` | engineering | complete |
| `02_ENGINEERING/API_CONTRACT.md` | engineering | complete |
| `02_ENGINEERING/ERROR_AND_REFUSAL_SPEC.md` | engineering | complete |
| `02_ENGINEERING/PROVENANCE_POLICY.md` | engineering | complete |
| `02_ENGINEERING/ADR/0001–0007` | engineering | complete |
| `03_QUALITY/TEST_PLAN.md` | quality | complete |
| `03_QUALITY/VALIDATION_PLAN.md` | quality | complete — 9 reproduction targets, all with expected values |
| `03_QUALITY/ACCEPTANCE_CRITERIA.md` | quality | complete |
| `04_RESEARCH/SOURCE_LIBRARY.md` | research | complete — 7 archived, 5 located-not-archived |
| `04_RESEARCH/STATE_OF_THE_ART_AND_NOVELTY.md` | research | complete |
| `04_RESEARCH/FILM_PROPERTIES.md` | research | complete |
| `04_RESEARCH/PRODUCE_AND_MAP_DATA.md` | research | complete |
| `04_RESEARCH/FOOD_PROPERTIES.md` | research | complete |
| `04_RESEARCH/OPEN_QUESTIONS.md` | research | complete — 11 open items |
| `05_REFERENCES/MANIFEST.json` | references | complete — 7 archived with sha256, 5 not obtained |
| `06_DECK/TECHNICAL_DECK_CONTENT.md` | deck | complete |

## 6. Non-claims

This folder does **not** claim:

- that the problem statement is complete or current (see §1);
- that any accuracy, coverage or performance figure exists for a system that has not been built — there
  is no such figure anywhere in this folder;
- that the recommended materials have been validated by physical testing — the validation is
  arithmetic reproductions of published results, stated in `03_QUALITY/VALIDATION_PLAN.md`;
- that the property database is complete — it holds what the archived sources contain, and
  `04_RESEARCH/OPEN_QUESTIONS.md` names what it does not;
- anything about competitors' solutions, of which none were examined.

## 7. Directory

```
SIH26236/
├── README.md                                  this file
├── GLOSSARY.md
├── 00_COVERAGE_MATRIX.md
├── 01_PRODUCT/                                problem, requirements, feasibility, roadmap
├── 02_ENGINEERING/                            design, specs, contracts, policy, ADR/
├── 03_QUALITY/                                test plan, validation plan, acceptance criteria
├── 04_RESEARCH/                               sources, state of the art, property data
├── 05_REFERENCES/                             MANIFEST.json + papers/ (7 archived PDFs)
└── 06_DECK/                                   technical deck content
```
