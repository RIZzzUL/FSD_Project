# ADR 0004 — Refusal over guessing when the inputs will not support an answer

**Status:** accepted · 2026-09-25

## Context

The problem statement's users are named as *"small food industries, startups, farmers, and local
manufacturers"* who *"often face difficulties … because of the lack of technical knowledge regarding
barrier properties, permeability, storage conditions, and food-packaging compatibility."*

That sentence defines the users as the people least able to supply the parameters the calculation needs.
The moisture-limited path requires a critical moisture content; the oxygen-limited path requires a
maximum oxygen tolerance. The archived metrology note states that the latter *"is different for each
food product, and should be decided by food scientists via sensory studies."*

So the system will frequently be asked a question it cannot fully answer. Three behaviours are
possible:

| Behaviour | Outcome |
|---|---|
| Substitute a default (a class average, a similar commodity) | A confident, specific, wrong number, delivered to someone who cannot detect it |
| Return a low-confidence flag with the guess | The same guess, plus a label that will be ignored once a number is printed |
| Refuse, naming the missing item | No number, but the user learns exactly what to measure |

## Decision

**Refuse.** When a required input is absent and not derivable from a graded source, the system returns a
refusal state (`R-02` … `R-06`) that must contain:

1. the missing item, named in domain terms;
2. **why** it is needed — which mechanism depends on it;
3. **how to supply it** — a sorption isotherm study, a sensory study, a supplier datasheet;
4. what would be unblocked by supplying it;
5. any partial result that *is* computable.

The refusal contract is `ERROR_AND_REFUSAL_SPEC.md` §3 and it is enforced: a refusal missing any of the
five fields is a defect.

**Two narrow exceptions, both disclosed:**

| Exception | Condition |
|---|---|
| A class-based respiration default | Only when a graded source defines the class for that commodity; returned with `basis: LITERATURE`, the class named, the source cited, and `W-ESTIMATED-INPUT` raised |
| A model-estimated parameter | Only from an estimate model registered in `estimate_model`, returned with the model id, its interval and `basis: ESTIMATED` |

In both cases the estimate is an **input** to a deterministic calculation, never a substitute for one,
and it is always visible in the response.

## Consequences

**Good**

- The failure mode is informative rather than misleading: the user learns which single measurement would
  unlock the answer, which is genuinely valuable to a small producer.
- It preserves the correspondence between what the system says and what the evidence supports, which is
  the basis of every other claim in this project.
- It makes the coverage gaps (**L-1 to L-9**) actionable instead of invisible: refusal frequency by
  commodity is a measurement of where the data needs investment, and a natural by-product of the design.
- It is defensible under questioning. *"Why didn't you answer?"* has a one-line answer: the parameter
  that decides the answer does not exist for that commodity, and here is what would supply it.

**Bad**

- A demonstration of a commodity whose parameters are not held produces a refusal rather than a result.
  This must be prepared for: the demonstration commodities must be chosen from those that *are*
  supported, and the refusal path must be shown deliberately as a feature rather than encountered as a
  failure.
- Users may read a refusal as a defect. The response text therefore leads with the mechanism and the
  remedy, and the client should present `next_best_action` prominently (`API_CONTRACT.md` §10).
- Fewer canned answers. Every supported commodity depends on real parameters in the store, so the
  commodity table becomes the critical path (`ROADMAP_AND_BACKLOG.md` Phase 1, epic E1.4).

## Alternatives rejected

| Alternative | Why rejected |
|---|---|
| Class-average defaults, disclosed | The disclosure is not read once a number is present, and the error is silent and product-specific. The archived note is explicit that the value differs per product. |
| A confidence score with every answer | Implies an ability to quantify confidence that does not exist here; the model's inputs are either present or not, so the honest expression is binary with a named cause |
| Refuse silently with an error code | Fails NFR-08 and the response-shape rule; a user who does not know what a critical moisture content is cannot act on `"error": "insufficient data"` |
| Ask the user for everything up front | Contradicts the one thing `or_overrides` exists for: the system should compute with what it has and ask only for what it needs |

## Evidence

- `PRD_TECHNICAL.md` §3 — the user profiles and their likely first failure point.
- `FEASIBILITY_AND_LIMITS.md` L-3 — the parameter gap and its basis in the source's own words.
- `ERROR_AND_REFUSAL_SPEC.md` §3, §4 — the contract and the good-versus-bad refusal example.
- `AGENTS`-independent precedent within this project: `PROVENANCE_POLICY.md` §7 records the same
  reasoning applied to the decision not to report an accuracy figure.
