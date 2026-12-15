# State of the Art and Novelty (SIH26236)

What already exists, where the gap is, and which novelty claims this project can actually defend.

**Rule applied throughout:** every claim in §5 is accompanied by the reason it is defensible and by the
nearest existing work that does *not* do it. Claims that could not be defended this way were removed
rather than softened.

---

## 1. The field, in three parts

The problem sits between three literatures that, in this folder's source set, do not cite each other:

| Part | Question it answers | Representative work here |
|---|---|---|
| **Packaging physics** | Given a product and a target, what barrier specification is required? | S-04 (OTR ↔ shelf life), S-02 (MAP design, film properties), S-05 (isotherm → shelf life) |
| **Material selection** | Given several candidates, which is best? | S-01 (rule-based + score), S-03 (four MCDM methods + sensitivity) |
| **Food composition** | What are the commodity's properties? | S-08 (Indian Food Composition Tables) |

**The structural gap:** the physics literature assumes the material is already chosen — it computes what
specification is needed for a given film. The selection literature assumes the requirement is already
known — it ranks candidates against criteria. **Neither closes the loop**, and the problem statement sits
exactly in that gap: it asks for a system that goes from a food commodity and storage conditions to a
recommended material *and* specification.

## 2. Scope comparison of the direct predecessors

| Aspect | S-01 Sanyang & Sapuan 2015 | S-03 Mahajan et al. 2023 | S-02 Mangaraj et al. 2014 | **This project** |
|---|---|---|---|---|
| Candidate set | Biobased polymers only | Biodegradable polymers only | Two designed laminates | **All seven families named in the PS** |
| Commodity scope | Fruits, dry food, dairy, food-service wares (categories) | None — material-only | Guava `cv. Baruipur` | **Commodity-specific, composition-backed** |
| Requirement computed from the product? | **No** — criteria are material properties | **No** — criteria are material properties | **Yes**, but only as an internal design step | **Yes, and returned as the primary output** |
| Barrier values | Qualitative ratings (Excellent…Poor) | Qualitative ratings (OPR, WVPR) | Measured, ASTM-attributed | **Measured, ASTM-attributed, condition-tagged** |
| Shelf-life prediction | No | No | Yes, via MAP equilibrium | **Yes, two relationships selected by case** |
| Explains *why* a candidate failed | No | No | No | **Yes — constraint, margin, conditions** |
| States which criterion decides the answer | No | Yes, as a research finding | No | **Yes, as a returned field** |
| Reports a model-versus-measurement shortfall | — | — | Reports both in a table | **Yes, and refuses to substitute the target** |
| Value provenance | Not stated per value | Literature-derived, not per value | Method per property | **Per value: source, method, conditions, grade** |
| Behaviour on insufficient input | — | — | — | **Refusal with an actionable remedy** |
| Cost / sustainability | Composition of the score | Cost and recyclability as criteria | No | **Criteria plus a frontier and a tension surfaced** |

The last four rows are the substance of §5.

## 3. The current published frontier

A 2026 paper in *Frontiers in Sustainable Food Systems* applied reinforcement learning to packaging
material selection, framed as state transitions, and reported a high performance score. Its internal
limitation is decisive for comparison: the transition dynamics are a **synthetic state-transition
function**, so the reported performance measures agreement with a hand-written reward and transition
model rather than with measured packaging behaviour.

**Why that matters for the novelty argument:** it shows the frontier moving toward learned policies over
simulated environments — which is precisely the design this project declined (`ADR/0001`), on the
grounds that the correct answer is computable and that a learned answer cannot be recomputed by the user.
The two designs are not competing on the same axis; one optimises a policy against a simulator, the other
derives a specification from published physics and shows its work.

## 4. The gap, in one paragraph

A producer today can find a property table (vendor, grade C), can find a research paper that ranks
polymers (but only within one family, and without connecting to their product), and can find a
textbook that says moisture migration limits shelf life. What is missing is the **chain**: from *this
commodity, this shelf life, this storage temperature and humidity* → to *the barrier specification this
requires* → to *which materials meet it, by how much, and which one of my own assumptions is deciding
the answer*. That chain is computable from published relationships, and nothing in the source set
assembles it end to end.

## 5. Novelty claims, each with its defence

### N-1 — The requirement is the primary output, not the material name

**Claim:** the system returns *the required WVTR, OTR and transmission ratio for your product and
conditions*, computed from the user's own inputs, as the first-class deliverable — before and alongside
any material recommendation.

**Defence:** S-01 and S-03 output a ranked material list; their criteria are the materials' own
properties, so the requirement never appears as an output. S-02 computes a requirement internally as a
design step for its own laminates. A specification expressed as *"you need ≤ X g·m⁻²·day⁻¹ at 38 °C,
90 % RH"* is grade-independent and therefore survives a change of supplier — a material name does not.

**Why it is good engineering, not a gimmick:** it is the only form of the answer that remains valid when
the user's available film changes, and it is verifiable by the user with a datasheet and a calculator.

### N-2 — The binding constraint is named

**Claim:** every recommendation states **which failure mechanism decided the answer** — moisture gain,
moisture loss, oxidation, or respiration — and computes the alternatives alongside it.

**Defence:** none of the three selection studies reports a binding mechanism; their rankings are a
weighted aggregate over criteria, so the answer cannot be attributed to a physical mechanism. But the
mechanism is what determines whether the answer is sensitive to the product's fat content or its
moisture content, and it is the single most instructive fact for a non-specialist user.

**Consequence for the design:** it forces both shelf-life relationships to be implemented and reconciled
(`ADR/0003`), which is real work rather than a labelling choice.

### N-3 — A model-versus-measurement shortfall is reported, not smoothed

**Claim:** where the model predicts a different outcome from the one targeted, the system returns both.

**Defence:** S-02's own Table 4 shows its CO₂ prediction (2.91 %) missing its target (4 %) and its
measurement (3.34 %) landing between. The paper reports this honestly in a research table; a *product*
would normally return the target as the specification. Making the shortfall a returned field is the
novelty, and it is the same discipline applied elsewhere in this project to accuracy claims.

### N-4 — Provenance is per value, and includes the measurement conditions

**Claim:** every property value carries its source, test method, grade and — mandatorily — the
temperature, relative humidity and driving force it was measured at.

**Defence:** S-02 attributes a method per property but not conditions per value in a comparable form;
S-03's inputs are literature-derived without per-value provenance; vendor tables give neither. The
demonstrated consequence is a **4.2× spread** between two credible published values for the same polymer
at the same thickness (`UNITS_AND_CONVENTIONS.md` §5). Mandatory conditions are the only defence, and no
source in the set enforces them.

### N-5 — Sensitivity is a returned field, not a research finding

**Claim:** the response states the most critical criterion, its criticality degree, and whether the top
pick survives re-weighting under three schemes.

**Defence:** S-03 computes the most critical criterion as a *research result* (WVPR; 14.1 %). No system
in the set returns it as part of a recommendation. Yet it answers the question a packaging engineer asks
first — *which of these input numbers, if wrong, changes my decision?* — and it converts an apparently
arbitrary weighting choice into a measured statement about robustness.

### N-6 — Linking the physics literature to the selection literature

**Claim:** the two literatures are joined: a computed barrier requirement *from the user's product*
becomes the constraint set that the selection methods then rank against.

**Defence:** this is the structural gap in §1. S-01 and S-03 select without computing a requirement from
a real commodity; S-02 and S-05 compute requirements for a specific product without a selection method.
The join is not a large engineering feat, but it is the thing the problem statement asks for and it is
absent from the source set.

### N-7 — Refusal as a first-class outcome with an actionable remedy

**Claim:** when the data cannot support an answer, the system says so and names the specific measurement
that would unblock it.

**Defence:** none of the sources addresses the insufficient-input case at all — they assume complete
parameter availability, which is exactly the assumption the problem statement says is false for its
target users. `ADR/0004` records the reasoning, and the refusal contract
(`ERROR_AND_REFUSAL_SPEC.md` §3) requires five populated fields.

### N-8 — India-specific composition and storage basis

**Claim:** commodity properties come from Indian national composition tables and storage defaults are
India-relevant.

**Defence:** S-08 is India-specific (528 foods, 151 components) and no source in the selection or physics
set is. Since fat content selects the governing failure mode and moisture content sets the budget, using
a foreign composition table would make the two most influential inputs approximate for exactly the users
the PS names. The novelty here is modest and it is a *correctness* claim, not a feature claim — stated
plainly.

## 6. What is explicitly **not** novel

Stated so the deck does not overreach:

| Not novel | Whose work it is |
|---|---|
| The OTR ↔ shelf-life correlation | S-04 |
| The moisture-limited requirement and the Heiss–Eichner model | S-05 |
| MAP mass balance, respiration model, perforation design | S-02 |
| WSM, WPM, WASPAS, TOPSIS, DoM aggregation, the MCC definition | S-03, and the MCDM literature it cites |
| The rule-and-constraint selection pattern with normalized scoring | S-01 |
| The five-point biodegradability grading scale | S-01 |
| Indian food composition data | S-08 |
| The observation that WVTR needs its driving force stated | S-06 |
| Multi-criteria selection of packaging materials at all | A substantial literature, of which two papers are read here |

**The honest framing:** the individual relationships are all published. The contribution is the assembly
— computing the requirement from the user's own commodity and climate, using it as a constraint set
rather than a criterion, disclosing which mechanism decided the answer, carrying measurement conditions
with every value, and refusing when the inputs will not support a result.

## 7. Why this is achievable rather than aspirational

| Enabler | Evidence |
|---|---|
| The arithmetic reproduces | All three S-04 examples match; V-1 |
| The physics is published and checkable | V-1 to V-6, each with an expected value |
| The selection methods have published results to check against | V-7 to V-9, including the dissent and the 14.1 % sensitivity figure |
| The composition data exists for India | S-08 archived |
| The hardest input gap has a named acquisition route | S-07 archived, 138 commodity summaries (Q-02) |
| The failure mode is informative rather than fatal | Refusal states with actionable remedies |

## 8. Where the novelty could be undercut

| Threat | Response |
|---|---|
| A reviewer asks why machine learning is not at the centre | `ADR/0001` answers it directly: the answer is computable, no labelled corpus exists, and a learned answer cannot be recomputed by the user. Machine learning is used where it does something rules cannot — estimating a missing parameter as a labelled input. |
| A reviewer asks for an accuracy figure | There is none, and `PROVENANCE_POLICY.md` §7 argues why inventing one would be the exact failure the PS describes. Reproduction of published results is the correctness argument. |
| A reviewer notes the individual methods are old | Conceded in §6. The claim is the assembly and the disclosure behaviour, not the formulas. |
| A reviewer notes the property data is thin | Conceded and quantified: `FILM_PROPERTIES.md` §5 lists coverage per family and `FEASIBILITY_AND_LIMITS.md` L-1 states it. The system's completeness flags make it visible at the point of use rather than in a footnote. |
| A reviewer compares against a learned-policy approach's reported score | Different axis: that work measures agreement with a synthetic transition model; this one reproduces published physical results and refuses when it cannot. |
