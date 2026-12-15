# Technical Deck Content (SIH26236)

**Scope:** the technical content of the presentation. Visual design, layout and copy tone are owned by
the design half of the team.

**Provenance rule for every number on every slide:** it appears in the numbers sheet in §1 with a
formula reference and a source. A number that is not in the sheet does not go on a slide
(`PROVENANCE_POLICY.md` §8).

**Deliberately absent from this deck: any accuracy percentage.** There is no classifier and the problem
statement asks for no metric (`PRD_TECHNICAL.md` §1.1, `PROVENANCE_POLICY.md` §7). Substituting a
plausible-looking figure would be the exact failure the problem statement describes.

---

## 1. Numbers sheet

Every quantitative claim available to the deck. Nothing else may be spoken as a number.

| # | Number | Where it is used | Formula / derivation | Source | Grade |
|---|---|---|---|---|---|
| 1 | **1.58 cm³** | slide 7 | 30 g × 75 mg/kg = 2.25 mg O₂ → ÷31.998 g/mol × 22 414 cm³/mol | S-04 | A (method) |
| 2 | **0.0183 cm³·pkg⁻¹·day⁻¹** | slide 7 | 2.0 × 0.0437 × 0.209 | S-04 | A |
| 3 | **86 days** | slide 7 | 1.58 ÷ 0.0183 | S-04 | A |
| 4 | **0.20 → 0.96 cm³·m⁻²·day⁻¹** | slide 7 | 1.58 ÷ 182 ÷ 0.0437 = 0.20; ÷ 0.209 = 0.96 | S-04 | A |
| 5 | **186 days** | slide 7 | 1.58 ÷ 0.0085 | S-04 | A |
| 6 | **4.0 g allowable gain** | slide 8 | 200 g × (0.04 − 0.02) | mass balance; inputs illustrative (Q-03) | — |
| 7 | **0.51 g·m⁻²·day⁻¹** | slide 8 | 4.0 ÷ (0.0437 × 180) = 0.5085, rounded half-up at the boundary | same | — |
| 8 | **6–10× too permeable** | slide 8 | PET at 3–5 vs required 0.51 | S-09 (range), grade C | C |
| 9 | **4.91 · 34.8 · 11.67 g·m⁻²·day⁻¹** | slides 8, 10 | as measured at 38 °C / 90 % RH | S-02 Table 3 | A |
| 10 | **0.51 vs 11.67 → 23×** | slide 8 | 11.67 ÷ 0.51 | S-02 + #7 | A / derived |
| 11 | **4.2× discrepancy** | slide 9 | 11.67 vs 2.80 for LDPE 40 µm | S-02 vs S-06 | A vs B |
| 12 | **≈1.9× driving force, ≈2.2× thermal** | slide 9 | 44.7 vs 23.8 mmHg; residual | derived from both sources | — |
| 13 | **25.7 → 617 → 129 cm³·m⁻²·day⁻¹** | slide 9 | ×24, then ×0.209 | S-02, S-06 §4 | A |
| 14 | **≈1 900 vs vendor 1 500–2 000** | slide 9 | 617 × 3.08 (own measured 10→25 °C factor) | S-02 × S-09 | A × C |
| 15 | **factor 3.08 / 2.91 / 3.05 per 15 K** | slide 9 | OTR ratios 10 °C → 25 °C for BOPP, PVC, LDPE | S-02 Table 3 | A |
| 16 | **TR_req = 3.846, RQ_eq = 0.954** | slide 11 | 2259.4 ÷ 587.4; × (0.04−0.0003)/(0.21−0.05) | S-02 Table 1 + Eqs. 10–12 | A |
| 17 | **7.54 / 7.19 cm³·kg⁻¹·h⁻¹** | slide 11 | implied respiration rates; inside the measured 2.3–14.5 range | S-02 | A |
| 18 | **target 5 % / 4 %** | slide 10 | design target | S-02 | A |
| 19 | **predicted 4.97 % / 2.91 %; measured 5.20 % / 3.34 %** | slide 10 | model vs observation at 1.00 kg, 10 °C | S-02 Table 4 | A |
| 20 | **24 h predicted vs 26 h measured** | slide 10 | equilibrium time | S-02 Table 4 | A |
| 21 | **12.47–15.23 kg·m⁻²** | slide 10 | 0.90 ÷ 0.0722 and 1.10 ÷ 0.0722 | S-02 | A |
| 22 | **128–200 % shelf-life extension; baseline 2–3 days at 25 °C** | slide 10 | as reported | S-02 | A |
| 23 | **PLA first under WSM/WPM/WASPAS; PHB first under TOPSIS** | slide 11 | published ranks | S-03 Table 5 | A |
| 24 | **PLA first after DoM aggregation** | slide 11 | published aggregate | S-03 §4.2 | A |
| 25 | **WVPR: 14.1 % weight drop flips the top pick to PHB** | slide 12 | most critical criterion, criticality degree | S-03 §4.3, Table 9 | A |
| 26 | **SCC order: WVPR > cost > EB > TS > OPR > MT > TM** | slide 12 | sensitivity coefficients | S-03 §4.3 | A |
| 27 | **PLA score 4.5395 / 4.0395 / 3.7564** | slide 11 | Σ (value − min)/(max − min) | S-01 Table 1 | A |
| 28 | **7.5 % critical moisture at a_w 0.6** | slide 8 | measured | S-05 | A |
| 29 | **1 423 days at 25 °C** | slide 8 | Heiss–Eichner | S-05 | A |
| 30 | **3.4× mobility of water** (optional) | not used | — | — | — |
| 31 | **151 components × 528 foods** | slide 4 | as published | S-08 | A |
| 32 | **138 commodity summaries** | slide 16 | as published | S-07 | A |
| 33 | **7 archived sources** | slide 13 | manifest | `MANIFEST.json` | — |
| 34 | **0.8 – 1.5 cm³·m⁻²·day⁻¹** | slide 8, 17 | Met-PET OTR at 23 °C / 0 % RH (100× barrier jump over 110–130 base PET) | S-13 | A |
| 35 | **0.5 – 1.2 g·m⁻²·day⁻¹** | slide 8, 17 | Met-PET WVTR at 38 °C / 90 % RH (>95 % moisture barrier boost from 30–40 nm Al) | S-13 | A |
| 36 | **< 0.05 cm³·m⁻²·day⁻¹** | slide 8, 17 | Al foil laminate hermetic ceiling (PET/Al/PE) | S-13 | A |
| 37 | **−50 °C vs 0 °C** | slide 9, 14 | Cold embrittlement boundary (LDPE ductile to −50 °C; BOPP brittle below 0 °C) | S-13 | A |
| 38 | **12 horticultural commodities** | slide 10 | Multicrop postharvest respiration and MAP gas matrix | S-14 | A |
| 39 | **10–15 % CO₂** | slide 10 | Fungistatic grey mold (*Botrytis cinerea*) suppression in strawberry MAP | S-14 | A |
| 40 | **2–5 ppm $[O_2]_{max}$** | slide 7, 17 | Auto-oxidation threshold for whole milk powder & infant formula | S-15 | A |
| 41 | **10–15 ppm $[O_2]_{max}$** | slide 7, 17 | Hexanal rancidity threshold for fried potato chips / namkeen | S-15 | A |
| 42 | **$a_w = 0.40$ / $M_c = 3.5\text{–}4.0\%$** | slide 8 | Crispness loss boundary for potato chips | S-15 | A |
| 43 | **$a_w = 0.50$ / $M_c = 5.5\text{–}6.5\%$** | slide 8 | Structural sogginess boundary for biscuits | S-15 | A |
| 44 | **Ventilation mandatory (MAP contraindicated)** | slide 10, 14 | Sprouting & bacterial soft rot prevention in alliums/potatoes | S-14 | A |

Number 30 is recorded as **not used** to demonstrate that the sheet is the gate: a figure that could
have been on a slide was dropped for lack of a source.

---

## 2. Slide content

### Slide 1 — Title

> **From a food commodity and a storage condition to a packaging specification**
> An intelligent packaging recommendation system for SIH26236

One line under it, which is the whole thesis:

> Selection today runs on analogy to a familiar product. The specification should run on arithmetic.

### Slide 2 — The problem, as a mechanism

The problem statement says it plainly: *"At present, packaging material selection is mostly dependent on
expert knowledge and manual analysis"* and small producers *"often face difficulties … because of the
lack of technical knowledge regarding barrier properties, permeability, storage conditions, and
food-packaging compatibility."*

Say the mechanism, not the symptom:

> The correct specification is determined by a few mass-transfer relationships. Those relationships need
> four inputs a small producer rarely has to hand — the product's critical moisture content, its oxygen
> tolerance, its respiration rate, and the film's properties **at the actual storage conditions**.
> So selection defaults to analogy. Analogy is usually right about the material family and frequently
> wrong about the specification.

Then the consequence, which is the reason the tool exists:

> A plain polymer film can be an order of magnitude too permeable for a dry product — and the same film
> can be perfectly suitable for another product. Nothing about the film's name tells you which case you
> are in.

### Slide 3 — What the problem asks for

Reproduce the deliverables verbatim, because they are short and concrete:

> *"Provide packaging recommendations based on food properties and environmental conditions."*
> *"Predict suitable barrier and permeability requirements."*
> *"Suggest packaging structures and thickness."*
> *"Recommend sustainable and recyclable alternatives."*
> *"Assist industries, farmers, startups, and researchers…"*
> *"Improve shelf life, reduce food wastage, and minimize packaging-related losses."*

Then the scope facts, stated rather than implied:

- 10 named input parameters · 8 named output specifications · the seven material families named ·
  5 optional features · 4 named technologies.
- **No accuracy metric is specified anywhere in the problem statement.** The clauses are functional.

*(This is `00_COVERAGE_MATRIX.md`: all 37 elements, each mapped to the document that handles it.)*

### Slide 4 — The chain the system builds

Four stages, drawn left to right:

```
commodity + storage condition
   → REQUIRED SPECIFICATION     (WVTR, OTR, CTR, transmission ratio)
   → CONSTRAINT FILTER          (which materials can physically deliver it)
   → RANKED SHORTLIST           (four documented methods, aggregated)
   → STRUCTURE + THICKNESS      (which layer does the work, at what gauge)
```

And the two inputs that make it possible: **Indian composition data — 151 components for 528 foods
(S-08)** — and the archived film property sets with their test methods.

The point to make: the arrow from left to right is the thing that does not exist today. Requirement
computation and material selection exist in separate literatures; nothing joins them.

### Slide 5 — The requirement is the deliverable

The single most important slide.

> We return **what the package must do**, computed from your product and your storage conditions — not
> just the name of a material.

Why this is the right output:

| A material name | A specification |
|---|---|
| Valid for the film we happened to hold | Valid for any supplier |
| Cannot be checked by the user | Checkable with a datasheet and a calculator |
| Changes meaning when the grade changes | Grade-independent |
| Learns one fact | Transfers to every future purchase |

Say the arithmetic is small enough to do on stage:

```
required WVTR  =  product mass × (critical − initial moisture)  ÷  (film area × shelf life)
```

### Slide 6 — The three relationships

| Mechanism | Relationship | Source |
|---|---|---|
| Oxidation | Required film OTR from allowable oxygen uptake over the target time | S-04, three worked examples |
| Moisture gain | Required WVTR from the allowable moisture gain | mass balance; the isotherm form is S-05 |
| Respiration | Coupled O₂/CO₂ balance giving the required transmission ratio and the equilibrium composition | S-02, Eqs. 7–14 |

And the rule that decides which applies — **which is itself reported**:

> The system names the **binding constraint**: moisture gain, moisture loss, oxidation, or respiration.
> It is computed from the commodity, reported on every recommendation, and it is what tells a user
> whether their fat content or their moisture content is deciding the answer.

### Slide 7 — Worked example: the arithmetic you can check in your head

Take the assumption set: 30 g product, 75 mg/kg oxygen tolerance, a 15 × 15 cm pouch.

| Step | Value |
|---|---|
| Oxygen the product may absorb | 0.03 kg × 75 mg/kg = 2.25 mg = **1.58 cm³** |
| A film at 2.0 cm³·m⁻²·day⁻¹ over 0.0437 m² in air | **0.0183 cm³ per package per day** |
| Resulting shelf life | **86 days** |
| Inverse: to reach 182 days | film must be **0.96 cm³·m⁻²·day⁻¹** |
| A measured package rate of 0.0085 | **186 days** |

Then the honest line, which is more impressive than a rounded number:

> The correlation assumes oxidation is the only end of shelf life and that the product consumes oxygen
> immediately, so the driving force is constant. If oxygen accumulates in a headspace instead, the model
> **over-predicts**. We state that assumption on every answer that uses this relationship.

### Slide 8 — Worked example: the number that flips the answer

A 200 g biscuit pack, 2 % to 4 % moisture, 180 days, 437 cm² of film:

```
allowable gain  = 200 g × (4 % − 2 %)            = 4.0 g
required WVTR   = 4.0 ÷ (0.0437 m² × 180 days)   = 0.51 g·m⁻²·day⁻¹
```

Test that against films that are perfectly ordinary in Indian packaging:

| Film | WVTR (38 °C, 90 % RH) | Verdict |
|---|---|---|
| PVC | **34.8** | fails |
| LDPE | **11.67** | fails |
| BOPP | **4.91** | fails |
| PET (vendor range) | **3–5** | **fails by 6–10×** |

> **A plain PET film is six to ten times too permeable for that biscuit pack.** No lookup table produces
> this fact. Only the arithmetic does — and it is the difference between a product that survives
> distribution and one that does not.

LDPE's measured 11.67 against the required 0.51 is a **23×** gap on the same product.

### Slide 9 — Why conditions are not a footnote: a 4.2× disagreement

Two credible published values for **the same polymer at the same thickness**:

| Source | Conditions | Value for LDPE at 40 µm |
|---|---|---|
| Archivally measured (ASTM E96) | 38 °C, 90 % RH | **11.67 g·m⁻²·day⁻¹** |
| National-lab report, thickness divided out | 25 °C, 1 atm basis | **2.80 g·m⁻²·day⁻¹** |
| | **Ratio** | **4.2×** |

Where the difference comes from: **≈1.9×** from the driving force (saturated vapour at 25 °C versus
90 % RH at 38 °C) and **≈2.2×** from the temperature activation of permeation over 13 K.

Then the validated conversion, which is the same point from the other direction:

```
BOPP measured 25.7 cm³·m⁻²·h⁻¹·ΔC⁻¹ at 10 °C
   × 24        →  617 cm³·m⁻²·day⁻¹ on a 100 % O₂ basis
   × 0.209     →  129 cm³·m⁻²·day⁻¹ in air
   × 3.08      →  ≈1 900 at 25 °C   |   independent vendor range: 1 500–2 000
```

> The temperature factor 3.08 comes from the polymer's own measured pair; the vendor range comes from a
> source that was never part of the same study. The conversion is validated **against a foreign source.**

**So:** every value in our database carries temperature, humidity and driving force as mandatory fields.
Not because it is tidy — because without them the system is wrong by a factor of four on the most common
polymer.

### Slide 10 — Fresh produce: a package that changes its own requirement

Respiration makes the package a feedback system: the produce consumes O₂ and emits CO₂, the film admits
and vents, and **the respiration rate itself depends on the atmosphere the film creates**. The
requirement is therefore a **band**, not a ceiling.

The archive supplies a case with both a prediction and a measurement:

| At 1.00 kg fill, 10 °C | O₂ | CO₂ | Equilibrium time |
|---|---|---|---|
| **Target** | 5 % | 4 % | — |
| **Model predicts** | 4.97 % | **2.91 %** | 24 h |
| **Measured** | 5.20 % | **3.34 %** | 26 h |

> **The CO₂ target is not reached — and we report the predicted value, not the target.** Both the model
> and the measurement miss it. A system that printed "5 % / 4 %" would be reporting the design intent as
> if it were the outcome.

Supporting facts to have ready: the design ratio `W_p : A_p` is **12.47–15.23 kg·m⁻²** (0.90–1.10 kg over
0.0722 m²); the reported shelf-life extension is **128–200 %**, against an unpacked baseline of
**2–3 days at 25 °C**. Quote both numbers — an extension percentage without its baseline inflates a
modest absolute gain.

### Slide 11 — Selection: four methods, and the one that disagrees

Selection runs WSM, WPM, WASPAS and TOPSIS, then aggregates by degree of membership.

The published result we reproduce:

| Method | Top-ranked polymer |
|---|---|
| WSM | PLA |
| WPM | PLA |
| WASPAS | PLA |
| **TOPSIS** | **PHB** — PLA is not first |
| **DoM aggregate** | **PLA** |

> **One method disagrees, and our output shows it.** The per-method ranks are returned alongside the
> aggregate. Averaging the dissent away would hide the fact that the answer depends on the method — and
> the same published study shows the answer also depends on the weights.

Independent check from a different study: the rule-and-constraint approach scores PLA **4.5395** for
fruit and **4.0395** for dry food. Two different research groups, two different methods, same conclusion
— and we reproduce both.

### Slide 12 — Sensitivity: which of your numbers decides the answer

This is the field a packaging engineer asks for first and no product returns.

| Quantity | Value |
|---|---|
| Most critical criterion | **water-vapour permeation rating** |
| Criticality degree | **14.1 %** — reduce that criterion's weight by 14.1 % and the top pick flips to PHB |
| Sensitivity order | WVPR > cost > elongation at break > tensile strength > oxygen permeation rating > melting temperature > tensile modulus |

And the rank-survival statement returned with every recommendation:

> **Does the top pick survive re-weighting under three schemes?** If not, the response says so. A
> recommendation whose winner changes when the weights move is a statement about the weights, not about
> the material — and the user is entitled to know which one they are holding.

### Slide 13 — Every number has a chain

```
returned value
  → formula          (PHYSICS_SPEC section, or a paper's equation number)
    → inputs[]       each labelled: request | user override | literature | estimate
      → source       citation · locator (table/equation/page) · grade · sha256
```

Two facts to state:

- **7 archived sources**, hash-verified, with the manifest recording access status for every source,
  including the ones we could not obtain.
- **No value enters without a source and a test method** — and for a barrier value, no value enters
  without temperature, humidity and driving force. This is enforced as a database constraint, not as a
  convention, because a convention survives until the first hurried entry.

Where a value is a model output rather than a measurement, it is labelled as one, with the model and its
interval attached. Measurements and estimates never look alike in an answer.

### Slide 14 — When we cannot answer, we say so

The problem statement's users are explicitly the people least likely to know their product's critical
moisture content. So the interesting case is the one where the system cannot compute an answer.

> **We refuse, and we name the measurement that would unblock it.**

A refusal carries five things: what is missing, **why** the mechanism needs it, **how to supply it**,
what it would unblock, and any partial result that *is* computable. If the oxygen-limited path can be
computed while the moisture-limited one cannot, we say so and compute the half we can.

Why this is a feature and not a shortcoming:

- A default substituted here is a confident, specific, wrong number delivered to someone who cannot
  detect it.
- Refusal frequency by commodity is a **measurement**: it tells us exactly which parameter to go and
  source next. It turns our data gaps into a work queue instead of a hidden weakness.

### Slide 15 — Cost and sustainability: the tension, surfaced

| Criterion | Basis |
|---|---|
| Cost | Non-beneficial, entered with a currency, a basis and a date. Never described as a market price. |
| Biodegradability | A published five-point grading scale — Excellent 5 … Poor 1 |
| Recyclability | Family-level class, `UNKNOWN` where unsourced |

Two things we return that a datasheet search cannot:

1. **The barrier-versus-cost frontier**, with **your requirement drawn on it** — so you can see what the
   last factor of two in barrier costs. The knee of the curve is named.
2. **The multi-material tension**: the best barrier performance usually means a laminate of incompatible
   polymers, which is usually *not* recyclable in a single stream. The top barrier pick and the most
   recyclable pick are frequently different materials. We say so rather than resolving it silently.

And the boundary: **this is not a life-cycle assessment.** It is a family-level rating with a stated
source, and the word *family-level* travels with it.

### Slide 16 — What this is, and what it is not

| Claimed | Not claimed |
|---|---|
| Required WVTR/OTR computed from your product and reproduced from a published correlation | That a packaged product will last as predicted; **no physical testing was done** |
| A ranked shortlist across all seven material families the problem statement names | That the property values match the specific film you will buy |
| Regeneration of a published MAP equilibrium and equilibrium time, checked against the measurement | Behaviour at humidities or temperatures outside the archived data |
| A rank sensitivity figure and a named binding constraint | A life-cycle assessment or a food-contact clearance |

The limits, itemised and quantified (`FEASIBILITY_AND_LIMITS.md`):

- **Property data covers three polymers in full** (LDPE, PVC, BOPP with ASTM-attributed values). One of
  the seven named families is fully covered; the rest are partial and flagged as such.
- **Humidity dependence of OTR is not modelled** — no source provides it.
- **Pinholes are not modelled.** A leak equivalent to 1 ppm water vapour gives 0.01 g·m⁻²·day⁻¹, which
  can dominate a good barrier, so high-barrier predictions are upper bounds.
- **The commodity side has a gap**: critical moisture content exists for one product and oxygen
  tolerance is a declared assumption. This is the largest limit and it is why refusal states exist.
- **One supported produce commodity.** 138 commodity summaries are archived (S-07) and their extraction
  is the highest-value next step on the plan.

Say the last two plainly. A demonstration that refuses correctly on an unsupported commodity is more
convincing than one that answers everywhere.

### Slide 17 — What is new here

| # | Contribution | Why it is defensible |
|---|---|---|
| 1 | The **requirement**, not the material name, is the primary output | The selection studies output rankings of materials; their criteria are the materials' own properties, so the requirement never appears as an output |
| 2 | The **binding constraint** is named on every answer | No study attributes its ranking to a physical mechanism; but the mechanism is what makes the answer sensitive to your fat or moisture content |
| 3 | Model-versus-measurement **shortfall reported, not smoothed** | The source reports its own CO₂ miss in a research table; a product would normally print the target |
| 4 | **Provenance per value**, conditions mandatory | Demonstrated as necessary by the 4.2× spread between two credible sources |
| 5 | **Sensitivity as a returned field** | The 14.1 % figure is a research finding in the literature; no product returns it |
| 6 | **The two literatures joined** | Physics computes requirements for a known film; selection ranks against a known requirement; the problem statement sits in the gap |
| 7 | **Refusal with an actionable remedy** | No source addresses the insufficient-input case, which is exactly the case the problem statement describes for its users |

And equally plainly, **what is not new**: the OTR↔shelf-life correlation, the isotherm shelf-life model,
the MAP equations, WSM/WPM/WASPAS/TOPSIS/DoM, the rule-and-constraint selection pattern, the Indian
composition data, and the observation that a transmission rate needs its driving force stated. All
published. **The contribution is the assembly and the disclosure behaviour.**

### Slide 18 — Why this is achievable, and what happens next

| Enabler | Evidence in hand |
|---|---|
| The arithmetic reproduces | All three worked examples match (86 days, 0.96, 186 days) |
| The physics is checkable | Nine reproduction targets, each with an expected value and a stated tolerance |
| The selection has published results to match | Ranks, the TOPSIS dissent, and the 14.1 % sensitivity figure |
| The composition data exists for India | 151 components × 528 foods, archived |
| The hardest input gap has a named route | 138 commodity summaries, archived, extraction pending |
| Failure is informative | Refusals name the measurement that would unblock the request |

Next, in order: extract the archived commodity summaries to close the produce gap; acquire
method-attributed properties for the remaining families; extract the normalization table needed for
numeric score assertions; and print the traceability payload so a recommendation can be re-derived from a
scan.

### Slide 19 — Questions we expect, and the answers

| Question | Answer |
|---|---|
| "Where is the accuracy number?" | There is no classifier — this is a computation, and the problem statement specifies no metric. Correctness is demonstrated by reproducing published results: nine targets, each with an expected value. |
| "Where is the machine learning?" | In two slots behind the deterministic core — estimating a missing commodity parameter or film property, always returned as a labelled estimate with its model and interval. It is not in the decision path, because a learned answer cannot be recomputed by the user. |
| "Isn't this just a lookup table?" | No. A lookup returns a film for a commodity. This returns the requirement the film must meet, computed from your shelf life, area, mass and storage conditions — and the same commodity changes requirement when any of those changes. |
| "What if I don't know my critical moisture content?" | The system refuses, tells you why that parameter decides the answer, and tells you that a sorption isotherm measurement supplies it. We do not guess it. |
| "Why do you have data for only a few polymers?" | Because values without a stated test method and conditions are not usable — the 4.2× slide. We would rather flag a gap than import a vendor number and call it measured. |
| "Can it tell me what film to buy?" | It tells you the specification to buy to. The commercial decision stays with you, and saying so is more useful than pretending otherwise. |
| "Does it work offline?" | Yes. Local data, no network dependency at request time — which is also what makes the output reproducible. |
| "What is the single best thing about it?" | The user can check the answer. Every number comes with its formula and its inputs, so a recommendation can be recomputed by hand or by a second supplier. |

---

## 3. What must not be said

| Never say | Say instead |
|---|---|
| An accuracy, precision or confidence percentage | "The nine reproduction targets and their expected values" |
| "Validated" without qualification | "The arithmetic reproduces the published results; no physical testing was performed" |
| "Predicts your product's shelf life" | "Computes the shelf life implied by the stated assumptions for these inputs" |
| "The best material" | "The highest-ranked material under these criteria, and here is the sensitivity" |
| "Eco-friendly" / "carbon footprint" | "Family-level recyclability and biodegradability ratings with a stated source" |
| "5 % O₂ / 4 % CO₂ maintained" | "Targets 5 %/4 %; predicts 4.97 %/2.91 %; measured 5.20 %/3.34 %" |
| "AI-powered" as the headline | Name what is computed and what is estimated, and where |
| "Works for all food products" | "Fully demonstrated for the supported commodity set; refuses correctly outside it" |
| "We handle every packaging material" | "Three families with method-attributed properties; the rest flagged by completeness" |
