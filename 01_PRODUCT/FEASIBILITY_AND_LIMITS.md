# Feasibility and Limits (SIH26236)

Two questions: **what can be built with the evidence actually in hand**, and **where does the evidence
stop**. The second is the more useful one, because it is what keeps a demonstration honest.

---

## 1. Why this problem is more tractable than it looks

The PS describes a selection problem whose inputs are physical constants and published measurements,
not events that must be observed to exist. That distinction matters:

| | A typical detection-style problem | This problem |
|---|---|---|
| Ground truth | Must be observed or labelled by an authority | Is a physical constant or a published measurement |
| Can it be verified by a third party? | Only with the same labels | Yes — by recomputing the arithmetic from the cited source |
| Does the evaluation need a labelled test set? | Yes | No — it needs a set of published values to reproduce |
| Failure mode | Missing labels | Missing property rows |

Verified this session: **all three worked examples in the archived OTR note reproduce exactly**, and the
archived guava study supplies measured equilibrium values to check a MAP solver against
(`VALIDATION_PLAN.md` V-1 to V-9).

## 2. What is achievable now

| Capability | Status | Backing |
|---|---|---|
| OTR ↔ shelf-life arithmetic in both directions | Working specification, examples reproduce | `P06_AMETEK_MOCON` — 86 days, 0.96 cc·m⁻²·day⁻¹, 186 days |
| Moisture-limited requirement from allowable gain | Working specification | Mass balance; form and variables from the Heiss–Eichner model |
| Isotherm-based time-to-critical | Working specification | `R03_Gichau_2020` — 7.5 % at a_w 0.6, 1 423 days at 25 °C |
| Temperature correction of film transmission | Working specification | `P02_Mangaraj_2014` Eq. 6 |
| Passive-MAP equilibrium and equilibrium time | Working specification, measured values available to check against | `P02_Mangaraj_2014` Table 4 |
| Micro-perforation design by removed disc area | Working specification | `P02_Mangaraj_2014` Eq. 19 |
| Rule-and-constraint filtering with a normalized score | Working specification, published rankings to check against | `P01_Sanyang_Sapuan_2015` Table 1 |
| Four-method MCDM with DoM aggregation | Working specification, published rankings and a sensitivity figure to check against | `P03_Mahajan_2023` |
| Most-critical-criterion analysis | Working specification | `P03_Mahajan_2023` — WVPR, 14.1 % |
| Film property records with method and conditions | Working for three polymers | `P02_Mangaraj_2014` Table 3, ASTM-attributed |

## 3. The nine limits

Each limit states what it is, how it was established, and what it changes about the deliverable.

### L-1 — Property data covers three polymers in full

**What it is.** The archived guava study reports thickness, WVTR, OTR at two temperatures, CTR at two
temperatures, seal temperature, haze, dart impact and tensile properties with the ASTM method named,
for **BOPP 45 µm, PVC 25 µm and LDPE 40 µm only**. The problem statement names seven material families:
LDPE, HDPE, PET, metalized films, aluminium foil laminates, biodegradable films, breathable films. One
of the seven (LDPE) is fully covered; the other six are not.

**Established by.** Reading `P02_Mangaraj_2014` Table 3 in full.

**What it changes.** The system can return a fully evidenced recommendation for LDPE and for the two
laminates the study designed. For the other families it must either (a) hold values from another graded
source, or (b) return a completeness flag. It must not silently fall back to a vendor range.

### L-2 — Values exist at a few measurement conditions, not as continuous functions

**What it is.** OTR is reported at 10 °C/90 % RH and 25 °C/70 % RH; WVTR at 38 °C/90 % RH. There is no
humidity dependence of OTR in the archived sources, and only two temperature points.

**Established by.** `P02_Mangaraj_2014` Table 3; `ADR/0005`.

**What it changes.** The Arrhenius correction (FR-07) is fitted from the two available temperature
points, which is the minimum for a slope. Interpolation between them is defensible; extrapolation to
5 °C or 40 °C is an extrapolation and must be reported as one. Humidity sensitivity is **not modelled**
and this is stated in the output rather than approximated.

### L-3 — Commodity parameters exist for a handful of products

**What it is.** The moisture-limited calculation needs the critical moisture content, the initial
moisture content and the isotherm slope. The archived evidence provides a complete worked set for
**one** product (amaranth–sorghum complementary food: 7.5 % at a_w 0.6, initial 5 g/100 g, aluminium
pouch). The oxygen-limited calculation needs a maximum oxygen tolerance; the archived note supplies
**75 mg/kg as an assumption** and explicitly states that the value differs per product and must be
decided by sensory study.

**Established by.** `R03_Gichau_2020`; `P06_AMETEK_MOCON` ("NOTE: the above calculations used a very
important value … should be decided by food scientists via sensory studies").

**What it changes.** This is the largest single limit. For most commodities the system must refuse the
moisture-limited calculation (refusal state R-02) rather than assume a value. The PS's users are
precisely the people least likely to know it, so the refusal text has to carry the practical remedy,
not just the complaint.

### L-4 — Respiration data is for one commodity

**What it is.** Respiration rates and the Michaelis–Menten parameters are given for guava cv. Baruipur
at 10, 15, 20 and 25 °C. Generic respiration classification (low/medium/high) is referenced in the
literature but no classification table is held in the archived sources.

**Established by.** `P02_Mangaraj_2014` §3, Table 4; `PRODUCE_AND_MAP_DATA.md` §2.

**What it changes.** The MAP path is fully demonstrated for guava and parameterised for nothing else.
A commodity respiration table is the highest-value acquisition on the list in `OPEN_QUESTIONS.md` Q-02.

### L-5 — Homogeneous-film assumptions, and defects are not modelled

**What it is.** The permeance relation `WVTR = P·Δp / L` assumes a homogeneous film. Multi-layer
laminates are handled by treating each layer's resistance in series, which is standard and valid for
pinhole-free layers. **Pinholes are not modelled**, and the archived laboratory report records that a
defect equivalent to 1 ppm water vapour produces a permeation rate of 0.01 g·m⁻²·d⁻¹, which can
dominate an otherwise excellent barrier.

**Established by.** `R04_PNNL-26070` §4.

**What it changes.** For high-barrier structures the predicted performance is an upper bound. The
system must state this wherever it recommends a barrier better than roughly 1 g·m⁻²·d⁻¹, because that
is where a single pinhole becomes the controlling term.

### L-6 — Cost data is not in the archived sources

**What it is.** Cost is a criterion in the archived MCDM work and is listed there in US $/kg, but the
values are presented as an input to that study, not as sourced market data, and no Indian-market cost
data is held.

**Established by.** `P03_Mahajan_2023` Table 1 (cost defined as a non-beneficial criterion, unit
US $/kg).

**What it changes.** Cost enters as a manual-entry field with an entry date and a named source, and the
cost-optimisation feature (F-03) is scoped as "compute the frontier for the costs you entered", never
as "tell me what this costs". `COST_AND_SUSTAINABILITY_SPEC.md` §3.

### L-7 — Sustainability is a family-level score, not an assessment

**What it is.** The archived rule-based work scores compostability on a five-point qualitative scale
(Excellent = 5 … Poor = 1) for biobased polymers. There is no life-cycle inventory, no
end-of-life pathway data for the Indian context, and no recyclability standard referenced.

**Established by.** `P01_Sanyang_Sapuan_2015` §"Biobased polymer material data acquisition".

**What it changes.** Sustainability is reported as a graded, sourced, family-level attribute with its
basis stated, and is explicitly **not** an environmental claim. The system must not present it as an
LCA result, which is the same discipline the design applies to accuracy figures.

### L-8 — Validation is arithmetic reproduction, not physical testing

**What it is.** The system's correctness is demonstrated by reproducing published numbers from the
archived sources (`VALIDATION_PLAN.md`). **No film was measured and no package was stored** during this
project. There is therefore no claim that a recommended structure performs as predicted in service.

**Established by.** The nature of the project: a software recommendation engine.

**What it changes.** Every output carries a statement that values are published figures under stated
conditions and are not measurements of the user's actual film. It also means the validation plan can be
executed in full without a laboratory, which is what makes it a checklist rather than a hope.

### L-9 — No Indian market-grade mapping and no food-contact adjudication

**What it is.** Film property values are for generic polymer grades at the thicknesses tested. Real
procurement specifies a supplier grade (for example "BOPP 45 µm, 20 µm coextruded heat-seal layer"),
whose properties differ from the generic figure. Separately, food-contact suitability depends on the
specific formulation, the migration testing performed and the jurisdiction's rules.

**Established by.** The archived sources name generic polymers, not grades; no regulatory text is held.

**What it changes.** The system recommends a *specification* (required transmission rate, structure and
thickness), which is grade-independent and therefore exactly what procurement needs. It flags the
food-contact constraint and names the applicable regime rather than clearing a material.

## 4. The honest position in one paragraph

Given the archived evidence, this system can compute a **defensible barrier requirement** for any
commodity whose critical moisture content and oxygen tolerance are known, reproduce the published
arithmetic that produces it, rank candidate films by four documented methods with a sensitivity figure,
and predict a passive-MAP equilibrium that can be checked against measured values. It cannot supply
commodity parameters it does not hold, it cannot model humidity dependence or pinholes, and it cannot
assert that a recommended structure will perform in service. Those four statements are the deliverable's
scope boundary, and stating them is what makes the parts that *are* claimed checkable.
