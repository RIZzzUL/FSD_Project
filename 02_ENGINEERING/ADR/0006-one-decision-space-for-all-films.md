# ADR 0006 — Conventional and biobased films share one candidate set

**Status:** accepted · 2026-09-25

## Context

The problem statement names both conventional and biobased families in one sentence: *"LDPE, HDPE, PET,
metalized films, aluminum foil laminates, biodegradable films, or breathable films."* It also names
sustainability and eco-friendly recommendation among the optional features.

The two archived selection studies take opposite approaches, and that disagreement is the context for
this decision:

| Study | Candidate set | Scope |
|---|---|---|
| `P01_Sanyang_Sapuan_2015` | biobased polymers only — PLA, PLA blends, starch blends | ranks only within the biobased family; compostability is a scored criterion |
| `P03_Mahajan_2023` | biodegradable polymers only — PLA, PBS, PBAT, PCL, PHB | same restriction, with sustainability as a criterion |

A system built by following either study literally would answer *"which biodegradable polymer should I
use"* rather than the problem statement's question, which is *"which packaging material should I use,
given that I may also care about sustainability."*

There is a second, physical reason not to segregate the families. Some of the requirements this system
computes (the worked example gives 0.51 g·m⁻²·day⁻¹) **cannot be met by a single mono-material film at
all**, biobased or not. They require a metalized or foil-containing laminate. A candidate set restricted
to the biobased families would return "no match" for a requirement that has a perfectly good answer.

## Decision

**One decision space.** All seven families named in the problem statement are candidates in the same
run, subject to the same hard constraints, scored on the same criteria, with sustainability as one
criterion among them.

Design rules:

| Rule | Detail |
|---|---|
| No family is privileged | No candidate is included or excluded on the basis of being biobased or conventional |
| Sustainability is a criterion, not a gate | Unless the user sets `sustainability_min_rating`, which then behaves as an ordinary hard constraint with its removals reported |
| Criteria direction is per-value | Biodegradability rating is beneficial (higher better); cost is non-beneficial |
| The tension is surfaced, not resolved | When the top barrier pick is a multi-material laminate with a recyclability caveat, the response states both and names the mono-material alternative with its margin (`COST_AND_SUSTAINABILITY_SPEC.md` §2.2) |
| A mixed structure is legitimate | A biobased seal layer on a conventional barrier layer is a valid structure and is composed by the ordinary structure builder, not special-cased |

## Consequences

**Good**

- The system answers the problem statement's question rather than one of the two studies' questions.
- Requirements that only laminates can meet remain answerable.
- The sustainability comparison is meaningful: a biobased film's rating is only informative *relative to*
  the alternatives, which requires them to be present. Ranking biobased films among themselves — as both
  studies do — cannot tell a user whether to switch from LDPE.
- The finding that a weight change on the water-vapour criterion reorders the ranking
  (`P03_Mahajan_2023`) becomes more useful, because it now applies across the whole space rather than
  within one family.

**Bad**

- The criterion set must include properties that the biobased literature does not report uniformly, so
  completeness flags do real work here. A candidate with a missing criterion cannot be scored on it, and
  `SELECTION_ALGORITHM_SPEC.md` §7 forbids composing a structure whose controlling layer has a partial
  completeness flag — which will occasionally rule out a biobased option for a structural reason rather
  than a performance one.
- Costs across conventionally very different price points make the cost criterion's spread large, which
  under entropy weighting will tend to give cost a high weight (`SELECTION_ALGORITHM_SPEC.md` §5). This
  is a known, disclosed behaviour rather than a defect, and the sensitivity analysis reports it.
- The polyolefins and foils have ASTM-attributed properties while several biobased families have only
  grade-C data. The grade is carried on the value, so the ranking can legitimately compare a grade-A
  value with a grade-C one **only if the response says so** — which it does via `W-LOW-COMPLETENESS`.

## Alternatives rejected

| Alternative | Why rejected |
|---|---|
| Two separate rankings, conventional and biobased, presented side by side | Pushes the choice of family onto the user, who is the person without the expertise to make it. Also makes requirements unanswerable when only one family can meet them. |
| Biobased-first, conventional as fallback | Inverts the physics: the requirement is computed first and the material follows. Also would recommend a biobased film that fails the barrier constraint, which is precisely the failure the PS describes. |
| Sustainability as a gate, excluding non-recyclable candidates by default | Removes the only structures that can meet high-barrier requirements, and represents an environmental judgement the system has no basis to make (`COST_AND_SUSTAINABILITY_SPEC.md` §1) |
| Follow `P01` and rank biobased only | Would not answer the problem statement |

## Evidence

- `PRD_TECHNICAL.md` §1 — the single sentence naming both conventional and biobased families.
- `P01_Sanyang_Sapuan_2015` and `P03_Mahajan_2023` — both restrict the candidate set; the divergence
  between them and the PS text is the reason this decision is needed.
- `FEASIBILITY_AND_LIMITS.md` L-1 — the property-data asymmetry between families that this decision
  makes visible rather than hides.
- `PHYSICS_SPEC.md` §2.2 — the worked requirement that no mono-material film meets.
