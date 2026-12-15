# Roadmap and Backlog (SIH26236)

**Dates are relative to 2026-09-25.**

**Binding constraint:** presentation content is due **before 30 September**. Website development
continues after that date. The consequence for planning is that the deliverable with a deadline is a
**document**, not a build — and everything on the critical path to 30 September must be completable
without a running system.

---

## Phase 0 — Technical foundation (this folder)

**Purpose:** do the analysis before writing code, so the code implements a decided design rather than
discovering one.

| Deliverable | Status |
|---|---|
| Coverage matrix over all 37 PS elements | complete |
| Requirements register (34) and traceability | complete |
| Physics specification with reproduced worked examples | complete |
| Selection specification with the published ranking as a check | complete |
| Units and conventions policy | complete |
| Data model with mandatory provenance columns | complete |
| API contract for the design half of the team | complete |
| Validation plan and acceptance criteria | complete |
| Graded source library and reference archive | complete — 7 PDFs archived with sha256 |
| Technical deck content | complete |

**Exit criterion:** every claim in the deck traces to a document and, where it is a number, to an
archived source or a formula in one.

## Phase 1 — Data spine

**Purpose:** the system is only as good as its property rows, and the row format is the whole
provenance argument. Build it first.

| Epic | Stories |
|---|---|
| E1.1 Material property schema | Create tables with mandatory value/unit/method/source/condition/entered_by/entered_at; enforce with constraints, not convention |
| E1.2 Reference data ingestion | Enter `P02_Mangaraj_2014` Table 3 in full (3 polymers × all properties); construct the polymer list named in the PS; mark each row's completeness |
| E1.3 Commodity schema | Commodity table with moisture, fat, pH, respiration class, critical a_w, critical moisture; completeness flag per commodity |
| E1.4 Reference commodity rows | Enter the Gichau worked case in full; enter rows for commodities where a graded source exists; leave the rest absent rather than estimated |
| E1.5 Validation harness | Executable version of `VALIDATION_PLAN.md` targets V-1 … V-9; fails loudly |

## Phase 2 — Physics engine

| Epic | Stories |
|---|---|
| E2.1 Oxygen-limited module | Forward and inverse calculation; reproduce all three archived examples as unit tests |
| E2.2 Moisture-limited module | Allowable gain, required WVTR, Heiss–Eichner time-to-critical |
| E2.3 Temperature correction | Arrhenius fitting from paired data points; refuse when only one point exists |
| E2.4 Binding-constraint resolver | Determine which failure mode binds and report it |
| E2.5 MAP solver | Coupled O₂/CO₂ mass balance with Michaelis–Menten respiration; reproduce Table 4 predicted and compare to measured (V-6) |
| E2.6 Perforation design | Removed-disc area calculation |

## Phase 3 — Selection engine

| Epic | Stories |
|---|---|
| E3.1 Constraint filter | Hard constraints from the five failure modes in the PS; report eliminations with the failed constraint |
| E3.2 Normalization | Benefit and non-beneficial normalization, with the method choice recorded |
| E3.3 Four methods | WSM, WPM, WASPAS, TOPSIS |
| E3.4 DoM aggregation | Degree-of-membership rank aggregation |
| E3.5 Weighting schemes | Equal-to-primary, entropy, CRITIC |
| E3.6 Sensitivity | Most critical criterion and criticality degree |
| E3.7 Structure builder | Laminate assembly and per-layer thickness from the requirement |

## Phase 4 — API and handover

| Epic | Stories |
|---|---|
| E4.1 Response schema | Implement `API_CONTRACT.md` including the rationale object |
| E4.2 Refusal states | Implement all refusal states with named missing items |
| E4.3 Provenance passthrough | Every value in the response carries its source record |
| E4.4 Traceability payload | Encode and decode the QR payload |
| E4.5 Handover session | Walk the design half through the contract; they build against a mock |

## Phase 5 — Optional features

F-02 sustainability scoring · F-03 cost frontier · F-14 scenario comparison · NFR-13 completeness
scoring. All depend on Phase 1–3 being stable.

---

## The five-day path to 30 September

Deck content is the deadline. Nothing below requires a working system.

| Day | Work | Output |
|---|---|---|
| 1 | Add OSM-analogue imagery discipline is **not** needed here; instead: freeze the slide list and the single claim per slide | Slide skeleton with claim per slide |
| 2 | Compute every number that appears on a slide, from the archived sources, and record the arithmetic | A numbers sheet: value, formula, source, page |
| 3 | Write the physics and selection slides from the numbers sheet; write the refusal/failure slide | Draft deck |
| 4 | Fact-check every number on every slide against its artifact; delete any number without an artifact | Checked deck |
| 5 | Rehearse; confirm every speaker can reproduce at least one number live | Submitted deck |

**Rule for the deck, non-negotiable:** no number appears on a slide unless it is in the numbers sheet
with a formula and a source. If a number is needed for narrative effect and has no source, it is
replaced by a statement of what would be measured.

## Backlog — not scheduled

| Item | Why it is not scheduled |
|---|---|
| Commodity parameter acquisition at scale | Requires a literature campaign; tracked as Q-02, Q-03 in `OPEN_QUESTIONS.md` |
| Humidity-dependent OTR model | No archived data |
| Pinhole and defect modelling | No archived data at the required resolution |
| Indian market grade mapping | Requires supplier engagement |
| Physical validation | Requires a laboratory |
| Multi-language output | Design-half decision; the API is text-agnostic |
| Image-based commodity entry | Explicitly out of scope (`PRD_TECHNICAL.md` §4.3) |

## Dependencies and ordering

```
Phase 0 (done)
   └── Phase 1 data spine
          ├── Phase 2 physics  ──┐
          └── Phase 3 selection ─┴── Phase 4 API ── design half builds UI
                                        └── Phase 5 optional
```

Phase 2 and Phase 3 are independent of each other and can proceed in parallel. Phase 4 depends on both
because the rationale object reports the binding constraint from Phase 2 alongside the ranking from
Phase 3.

## Definition of done — first release

1. Every AC in `ACCEPTANCE_CRITERIA.md` passes.
2. Every V target in `VALIDATION_PLAN.md` passes as an executed test, not a manual check.
3. A fully specified request returns a recommendation with a complete rationale.
4. An underspecified request returns the correct refusal state with the missing item named.
5. No property value in the database lacks a source, a method and a condition set.
