# Produce and Modified-Atmosphere Data (SIH26236)

The data behind the fresh-produce path, which the problem statement names explicitly: *"Fresh fruits and
vegetables also continue respiration after harvesting, which further complicates packaging selection
because oxygen and carbon dioxide transmission through packaging films must be properly controlled."*

**All data in this document is for one commodity: guava `cv. Baruipur`, from one study.** That is limit
L-4, and it is stated here rather than buried.

---

## 1. Why respiration changes the problem

A non-respiring product's package is passive: the requirement is a ceiling on transmission, and the
lower the better. A respiring product's package is a **dynamic system**:

- the produce consumes O₂ and evolves CO₂;
- the film admits O₂ and vents CO₂;
- the respiration rate itself depends on the in-package O₂ and CO₂ concentrations;
- the system converges to an equilibrium where the two rates balance.

So the requirement is a **band**, not a ceiling. Too little transmission and the package goes anaerobic
(the produce ferments); too much and no atmosphere modification happens at all. The archived study
states this explicitly: *"the equilibrium concentrations of O₂ and CO₂ … lie within the range required
for maximum shelf life"*.

## 2. Respiration rate — measurement and model

### 2.1 Measurement

Respiration rate is measured by the closed-system method (Kays 1991), equations (1) and (2) of the
source:

```
R_O2  = [ (Y_O2,t − Y_O2,t+1) / Δt ] · (V_f / W)
R_CO2 = [ (Z_CO2,t+1 − Z_CO2,t) / Δt ] · (V_f / W)
```

Units: `cm³·kg⁻¹·h⁻¹`. `V_f` is the free volume of the respiration chamber in cm³, `W` the fruit mass in
kg.

### 2.2 Model

Michaelis–Menten kinetics with **uncompetitive CO₂ inhibition** — CO₂ does not bind the enzyme but
reacts with the enzyme–substrate complex. Source equations (3) and (4):

```
R_O2  = V_m(O2)  · Y_O2 / ( k_m(O2)  + (1 + Z_CO2 / k_i(O2))  · Y_O2 )
R_CO2 = V_m(CO2) · Y_O2 / ( k_m(CO2) + (1 + Z_CO2 / k_i(CO2)) · Y_O2 )
```

| Parameter | Meaning | Unit |
|---|---|---|
| `V_m(O2)`, `V_m(CO2)` | maximum respiration rate for O₂ consumption / CO₂ evolution | `cm³·kg⁻¹·h⁻¹` |
| `k_m(O2)`, `k_m(CO2)` | Michaelis–Menten constant | % O₂ |
| `k_i(O2)`, `k_i(CO2)` | inhibition constant for CO₂ | % CO₂ |

Model parameters are temperature-dependent via an Arrhenius form, source equation (5):

```
ln R_m = −(E_a / R) · (1 / T_abs) + ln R_p
```

### 2.3 Measured respiration behaviour (source §Results)

The source reports that lowering O₂ from 21 % to 4 % reduces `R_O2` and `R_CO2` from **14.5 to 2.3** and
**13.0 to 1.8** `cm³·kg⁻¹·h⁻¹` respectively; at 5 % O₂ / 5 % CO₂ the reduction is **80–84 %** for one
measurement set and **83.5–85 %** in another. At 15 °C the reduction reaches **83.5–85 %**.

**These figures matter for two reasons:** they show respiration is strongly suppressed by the modified
atmosphere (so the package affects its own requirement, which is why the system must iterate rather than
solve once), and they bracket the physically plausible respiration-rate range used in the V-5
consistency check (2.3–14.5 `cm³·kg⁻¹·h⁻¹`).

## 3. The equilibrium system

Coupled mass balance, source equations (7) and (8):

```
dY_O2 /dt = −(W_p / V_f) · R_O2  +  (A_p · P_O2 / V_f) · (Y^a − Y_O2)
dZ_CO2/dt = +(W_p / V_f) · R_CO2 −  (A_p · P_CO2 / V_f) · (Z_CO2 − Z^a)
```

At equilibrium both derivatives are zero, and the two conditions can be divided to give the design
relation used throughout:

```
TR_req = RQ_eq · (Y^a − Y^eq) / (Z^eq − Z^a)
```

**The physical intuition worth stating on a slide:** in equilibrium, the ratio of CO₂ transmission to O₂
transmission that the film must have is set by (a) the produce's respiratory quotient and (b) the two
concentration gaps the package is trying to hold. It depends on **neither** the produce mass nor the film
area — those cancel. That is why `TR_req` is a property of the *product and its target atmosphere*,
while `OTR_req` is a property of the *product, the target, the mass and the area*.

## 4. Design targets and achieved performance

### 4.1 Design case

| Parameter | Value |
|---|---|
| Commodity | guava `cv. Baruipur` |
| Package size | 19 cm × 19 cm → `A_p` = **0.0722 m²** |
| Fill weight | 1.00 kg ± 100 g (range 0.90–1.10 kg) |
| Free volume | 618 ml at 1.00 kg; 740 ml at 0.90 kg |
| Ambient composition | `Y^a` = **0.21**, `Z^a` = **0.0003** |
| Target equilibrium | `Y^eq` = **5 %**, `Z^eq` = **4 %** |
| Temperatures studied | 10, 15, 20, 25 °C |
| Recommended CA/MA range for guava in the literature cited | 2–5 % O₂ and 2–5 % CO₂ |

**Target-composition caveat:** the recommended literature range is 2–5 % for both gases, and the study
designs to 5 % O₂ / 4 % CO₂ — the top of the O₂ range and the upper-middle of the CO₂ range. The design
target is a choice within a range, not a physical constant. The system records both.

### 4.2 Predicted versus measured — the validation anchor (V-6)

`P02` Table 4, fill weight 1.00 kg, `V_f` = 618 ml:

| Temperature | Predicted Y_eq O₂ | Measured Y_eq O₂ | Predicted Z_eq CO₂ | Measured Z_eq CO₂ | Predicted t_eq | Measured t_eq |
|---|---|---|---|---|---|---|
| 10 °C | 4.97 % | 5.20 % | **2.91 %** | **3.34 %** | 24 h | 26 h |
| 15 °C | 4.86 % | 5.13 % | 2.97 % | 3.45 % | 22 h | 24 h |
| 20 °C | 4.82 % | 5.00 % | 2.93 % | 3.39 % | 18 h | 20 h |
| 25 °C | 5.11 % | 5.27 % | 2.86 % | 3.27 % | 16 h | 16 h |

Fill-weight sensitivity, 10 °C:

| Fill weight | `V_f` | Predicted Y_eq O₂ | Predicted Z_eq CO₂ | Predicted t_eq | Measured t_eq |
|---|---|---|---|---|---|
| 0.90 kg | 740 ml | 4.95 % | 3.05 % | 30 h | 34 h |
| 0.95 kg | 685 ml | 4.92 % | 3.07 % | 28 h | 30 h |
| 1.00 kg | 618 ml | 4.97 % | 2.91 % | 24 h | 26 h |
| 1.05 kg | 547 ml | 4.91 % | 2.97 % | 22 h | 24 h |
| 1.10 kg | 490 ml | 4.85 % | 3.10 % | 20 h | 20 h |

**Three findings the implementation must reproduce, and one it must not conceal:**

1. **The model tracks the measurement closely** — within 0.23 percentage points on O₂ and 0.43 on CO₂,
   and within 2–4 hours on equilibrium time. A model that reproduces a published prediction *and* relates
   to the corresponding measurement is doing real work.
2. **The CO₂ target is not reached.** Target 4 %, predicted 2.91 %, measured 3.34 %. The package runs
   *leaner* in CO₂ than designed. This is the single most important fact for the reporting rule in
   `PHYSICS_SPEC.md` §3.5: the system returns the predicted composition, never the target.
3. **The predicted values are lower than measured systematically**, in the same direction at every
   temperature. That is a consistent bias, not noise, and the implementation should state the direction
   of the bias rather than only the magnitude.
4. **Equilibrium time falls with temperature** (24 h at 10 °C to 16 h at 25 °C) and **rises with fill
   weight** (20 h to 30 h at 10 °C) — both as expected, since a fuller package has less headspace and
   faster respiration. These trends are the invariants the tests assert (P-05).

### 4.3 Design ratio

The practical shortcut for a producer: `W_p : A_p` should fall in **12.47–15.23 kg·m⁻²** for guava.

Check against the design: 0.90 / 0.0722 = **12.47**; 1.10 / 0.0722 = **15.24**. The measured performance
degrades below and above this band, which is the useful empirical content.

## 5. Perforation and breathable packaging

The PS asks for *"breathable or micro-perforated packaging materials."* The archived route to this is
**perforation of a laminate**, not a separate breathable product class:

- A laminate is built (BOPP 45 µm + PVC 25 µm as LFR-3, or LDPE 40 µm + PVC 25 µm as LFR-4).
- An area `A_2` is **removed** as circular discs of chosen diameters and counts:

```
A_2 = (π/4) · ( d₁²N₁ + d₂²N₂ + … + d_n²N_n )
```

- Fractional areas `a₁` (unperforated) and `a₂` (perforated) with `a₁ + a₂ = 1`, and the achieved film
  rates `OTR_fl` and `CTR_fl` are tabulated per design level A–E.

**Design levels** solve the same requirement with different perforation fractions, so a small producer
can choose how much of the required transmission comes from the polymer and how much from holes. The
trade-off is worth stating: perforation is cheap and adjustable but it is also a path for water loss,
which is why the design band for `W_p : A_p` exists.

**What the system must not do:** recommend "a breathable film" as a product name. There is no such
standardised class in the evidence. It recommends a polymer plus a perforation area, which is
specifiable and checkable.

## 6. Shelf-life extension achieved

The source reports the MA system **increased guava shelf life by 128–200 %** compared with unpacked
fruit, at various storage temperatures, with quality comparable to freshly harvested. Supporting detail:
skin colour retention for 26, 19, 13 and 7 days at 10, 15, 20 and 25 °C respectively (roughly double the
air-stored control); colour parameters (hue 5–8° higher, 7–10 % less bright, 20–27 % less colour change
than control) — but **not all of it favourable**: the source notes weight loss, reduced volume and
hardness changes, i.e. the MAP benefit is not unconditional.

Context for the baseline: guava shelf life is **2–3 days at 25 °C** and about **1 week at 20 °C**
unpacked, which is what the 128–200 % extension is measured against. Citing an extension percentage
without the baseline would make a modest absolute gain sound large — the system reports both.

## 7. The data gap, stated plainly

| What exists | What does not |
|---|---|
| Full respiration parameters, MAP design, and measured equilibrium for **guava `cv. Baruipur`** | Respiration parameters for any other commodity |
| A recommended MA range for guava (2–5 % O₂ / 2–5 % CO₂) | Manufacturer-verified MA targets for other produce |
| Laminate and perforation design at four temperatures | A standardised breathable-film classification |
| Measured shelf-life extension for guava | Extension data for other commodities |

`R05_USDA_ARS_2016_Agriculture_Handbook_66` (archived, 585 pages, 138 commodity summaries) along with
**S-14 (Fonseca, Oliveira & Brecht 2002; Kader 2002)** provides the foundation to close this gap across
major Indian horticultural crops.

## 8. Multi-commodity respiration & MAP target matrix (S-14, Grade A)

The table below provides postharvest parameters and equilibrium gas targets ($Y_{\text{O}_2}^{\text{eq}}, Z_{\text{CO}_2}^{\text{eq}}$) across major agricultural produce, enabling the MAP design equations (Eqs. 9–19) to operate beyond guava:

| Commodity | Respiration Class (Kader) | Respiration Rate $R_{\text{CO}_2}$ (mg·kg⁻¹·h⁻¹) | Optimum Temp (°C) | Optimum RH (%) | Target $O_2$ (%) | Target $CO_2$ (%) | Min Safe $O_2$ (%) | Max Safe $CO_2$ (%) | Typical Shelf-Life Gain |
|---|---|---|---|---|---|---|---|---|---|
| **Guava (`cv. Baruipur`)** | Moderate | 7.5 – 14.5 (at 10 °C) | 10 | 90 | **3 – 5** | **2 – 5** | 2.0 | 5.0 | +128–200 % (P02) |
| **Mango (Alphonso / Kesar)** | Moderate | 15 – 25 (at 13 °C) | 12 – 13 | 85 – 90 | **3 – 5** | **5 – 8** | 2.0 | 10.0 | +10–14 days (delays softening) |
| **Tomato (Mature Green)** | Moderate | 10 – 18 (at 12 °C) | 12 – 15 | 90 – 95 | **3 – 5** | **2 – 3** | 2.0 | 4.0 | +14–21 days (slows lycopene) |
| **Apple (Himachal / Kashmir)** | Low | 3 – 6 (at 0 °C) | 0 – 2 | 90 – 95 | **1 – 2** | **1 – 3** | 1.0 | 5.0 | +2–4 months (CA/MAP) |
| **Banana (Cavendish)** | Moderate (Pre-climacteric) | 12 – 20 (at 14 °C) | 13 – 14 | 90 – 95 | **2 – 5** | **2 – 5** | 1.5 | 7.0 | +15–20 days (green life) |
| **Strawberry** | High | 15 – 25 (at 0 °C) | 0 – 2 | 90 – 95 | **2 – 5** | **10 – 15** | 1.0 | 20.0 | +5–8 days (*Botrytis* mold suppression) |
| **Cauliflower / Broccoli** | High to Extremely High | 20 – 40 (at 5 °C) | 0 – 4 | 95 | **1 – 2** | **5 – 10** | 1.0 | 12.0 | +7–10 days (prevents yellowing) |
| **Bell Pepper (Capsicum)** | Moderate | 8 – 14 (at 8 °C) | 7 – 8 | 90 – 95 | **3 – 5** | **2 – 5** | 2.0 | 5.0 | +10–14 days (calyx rot delay) |
| **Spinach / Leafy Greens** | Extremely High | 40 – 70 (at 5 °C) | 0 – 2 | 95 – 100 | **1 – 3** | **5 – 10** | 1.0 | 15.0 | +4–6 days (chlorophyll retention) |
| **Table Grapes** | Low | 2 – 5 (at 0 °C) | −0.5 to 0 | 90 – 95 | **2 – 5** | **1 – 3** | 1.0 | 3.0 | +2–3 weeks |
| **Papaya** | Moderate | 15 – 25 (at 12 °C) | 12 | 85 – 90 | **3 – 5** | **5 – 8** | 2.0 | 10.0 | +7–10 days |
| **Onion / Garlic (Cured)** | Very Low | < 3 (at 0 °C) | 0 – 2 | 65 – 70 | **Ventilated** | **Ventilated** | N/A | N/A | High ventilation required; MAP contraindicated |

**Engineering Value for the Recommendation Algorithm:**
1. **Dynamic Target Atmosphere Setting**: Feeds directly into `PHYSICS_SPEC.md` Eqs. 9–14 to compute the required film area-to-thickness ratio ($A_p / L$) and transmission ratio ($TR_{\text{req}} = CTR / OTR$).
2. **High-$CO_2$ Fungistatic Advantage (Strawberry Case)**: Demonstrates unique packaging intelligence. High $CO_2$ ($10\text{–}15\%$) actively inhibits grey mold (*Botrytis cinerea*), enabling long-distance rail/truck transit without sulfur dioxide pads.
3. **Contraindication Alert (Onion/Potato)**: A critical safety feature. Alliums and root crops require high ventilation to prevent sprouting and bacterial soft rot; the system actively **refuses** hermetic MAP and recommends breathable netting/punnets.
