# Food Properties (SIH26236)

The commodity-side data: composition, water activity, critical moisture content, and the isotherm model
that converts them into a shelf-life prediction.

---

## 1. What the calculations need from the food side

| Requirement input | Symbol | Where it comes from | Held? |
|---|---|---|---|
| Initial moisture content | `X_i` | IFCT 2017 composition tables | Yes, per commodity |
| Oil / fat content | — | IFCT 2017 | Yes, per commodity |
| pH | — | **Not in IFCT** | No — gap (§5) |
| Critical moisture content | `X_c` | Sorption isotherm studies | **For one product only** |
| Critical water activity | `a_w,c` | Literature; commonly 0.6 for microbiological stability | Yes, as a rule with a source |
| Isotherm slope | `S` | The product's own sorption isotherm | **For one product only** |
| Equilibrium moisture content in ambient | `X_e` | Isotherm at the storage humidity | **For one product only** |
| Maximum oxygen tolerance | `c_O2,lim` | Package-specific sensory studies | **No — assumed in the source, declared as an assumption** |

The right-hand column is the honest summary: **composition is well covered; the quantities that drive the
shelf-life calculation are not, except for one product.** That is limit L-3.

## 2. Composition — `R06`, Indian Food Composition Tables 2017 (grade A)

**Source:** National Institute of Nutrition (ICMR), Hyderabad. Archived, 585 pages.

| Property | Value |
|---|---|
| Food components | **151 discrete food components** |
| Foods covered | **528 key foods** |
| Provenance | All data generated within India, as the preface states |
| Prior edition | First Indian FCT published 1937, updated continuously since |

**Why this source matters more here than a Western table would.** The problem statement's users are
Indian small producers, farmers and startups. Composition values determine which failure mode binds (via
fat content) and the moisture budget (via initial moisture). Using a composition table for a different
food supply would make the two most influential inputs approximate for exactly the users the PS names.

**Caveats:**
- 528 foods is broad, not exhaustive, and variety-level differences exist (the guava study itself
  distinguishes `cv. Baruipur` from Allahabad Safeda, Lucknow-49, Nagpur Seedless and Dharwar).
- Composition values are per 100 g edible portion; the system must convert to the package fill mass and
  state the basis.

**Extraction scope for the first release:** the moisture, fat/oil and protein columns for the commodity
list, plus a mapping to local names. That is a bounded extraction from a well-structured table, and it
should be scripted like every other ingestion (`DATA_ACQUISITION.md` §1).

## 3. Water activity and critical moisture

### 3.1 The thresholds that matter

| `a_w` | Significance | Source basis |
|---|---|---|
| **0.6** | microbiological stability generally assumed to stop (though chemical reactions such as lipid oxidation and browning continue) | `R03_Gichau_2020` introduction |
| **0.7** | microbial activity slowed | same |
| **0.3 or below** | target for successful preservation of dried foods | same |
| **0.43** | upper bound of BET model applicability | same, Table 1 |
| **0.75** | upper bound of the Kühn model | same, Table 1 |
| **0.95** | upper bound of GAB and Oswin and Caurie applicability | same, Table 1 |

**Rule that follows directly from this table:** a sorption model may not be applied outside its stated
`a_w` range. BET is named specifically as overestimating sorption above 0.45, so it is not usable across
the range a storage calculation needs. This is `R-09` in `ERROR_AND_REFUSAL_SPEC.md` §4.

### 3.2 Sorption models available (source Table 1)

| Model | Form | Valid `a_w` |
|---|---|---|
| **BET** | `M_eq = M_o·C_b·a_w / [(1 − a_w)(1 + (C_b − 1)a_w)]` | < 0.43 |
| **GAB** | `M_eq = M_o·C_g·K_g·a_w / [(1 − K_g a_w)(1 + (C_g − 1)K_g a_w)]` | < 0.95 |
| **Oswin** | `M_eq = A·[a_w/(1 − a_w)]^B` | < 0.98 |
| **Smith** | `M_eq = A + B·ln(1 − a_w)` | > 0.6 |
| **Kühn** | `M_eq = A/ln(a_w) + B` | < 0.75 |
| **Caurie** | `1/M_eq = (1/(C_c·M_o))·[(1 − a_w)/a_w]^(2C_c/M_o)` | < 0.98 |

`M_eq` in g/100 g. The source fitted all six to measured data over `a_w` 0.11–0.97 at 25, 30 and 35 °C.

### 3.3 The reference product — the only complete set in this folder

`R03_Gichau_2020`, amaranth–sorghum complementary food (90:10 amaranth:sorghum, steeped and germinated).

| Quantity | Value | Note |
|---|---|---|
| **Critical moisture content at `a_w` = 0.6** | **7.5 %** | The number that drives the moisture-limited calculation for this product |
| Initial moisture content | **5 g/100 g** | As used in the published shelf-life estimate |
| Isotherm type | Type II (sigmoidal), Brunauer classification | Monolayer–multilayer sorption |
| Monolayer moisture, BET | **2.875–3.146 g/100 g** over 25–35 °C | R² > 0.99 |
| Monolayer moisture, GAB | **2.903–3.236 g/100 g** over 25–35 °C | R² > 0.97 |
| Net isosteric heat of sorption | **2.6–16.1 kJ·mol⁻¹** over 2–8 g/100 g | Falls sharply below 4 g/100 g |
| Crossover point | ≈ **8.6 g/100 g** | Above it, equilibrium moisture increases with temperature |
| Equilibration time for the measurements | 7–28 days | Depends on temperature and `a_w` |

**Model fit comparison, which is instructive beyond this product:** Smith gave the best percentage RMSE
(≤ 4.2 %) and BET the best R² (> 0.99), **but GAB was judged superior overall** because it fits
adequately (RMSE < 8.4 %, R² > 0.97) across the wider range 0.1–0.95 that matters in practice. The
lesson for the implementation: **selecting a model by one fit statistic alone picks the wrong model.**
The selected model is stored as configuration with the reasoning recorded, not chosen inside code.

## 4. The Heiss–Eichner shelf-life model — `R03`

### 4.1 Formula and variables

Reproduced with the source's own variable definitions:

```
sf = ln[ (X_e − X_i) / (X_e − X_c) ]  /  [ (P_c · A) / (W_s · P_o / S) ]
```

| Variable | Definition (source wording condensed) | Unit |
|---|---|---|
| `sf` | Estimated shelf life | days |
| `X_e` | Equilibrium moisture content of the unpacked product in contact with the atmosphere; depends on temperature, RH and the product isotherm | g/g dry basis |
| `X_c` | Moisture content corresponding to the safe storage `a_w` (0.6 generally used) | g/g dry basis |
| `X_i` | Initial moisture content | g/g dry basis |
| `P_c` | Package permeability constant to moisture vapour | kg H₂O·µm·m⁻²·day⁻¹·mmHg⁻¹ |
| `P_o` | Vapour pressure at the storage temperature | mmHg |
| `A` | Package surface area | m² |
| `W_s` | Product dry matter in the package | kg |
| `S` | Slope of the product isotherm between `X_e` and `X_c`, assumed linear | — |

Conditions the source used: 25–35 °C representing Kenyan ambient, **75 % RH** as the highest humidity in
high-temperature areas, and an assumed fill of **0.250 kg per package**.

### 4.2 What the model adds over a simple mass balance

| | Simple mass-balance ceiling (`PHYSICS_SPEC.md` §2.2) | Heiss–Eichner |
|---|---|---|
| Driving force | constant | declines as the product approaches `X_e` |
| Isotherm | ignored | slope `S` appears explicitly |
| Output | an upper bound on WVTR | a **time** to reach `X_c` |
| Inputs needed | mass, two moistures, area, time | mass, three moistures, `S`, `P_c`, `P_o`, area |

The ratio `(X_e − X_i)/(X_e − X_c)` is the model's core: it is the fraction of the available moisture
headroom that has been used, expressed logarithmically. When `X_i` approaches `X_c` the numerator
shrinks and shelf life collapses — a behaviour the simple ceiling cannot express, and the reason both
relationships are implemented (`ADR/0003`).

### 4.3 Why this model is worth including even with a caveat

It is the **only relationship in this folder that predicts when a food product's moisture will reach its
critical value**, incorporating the package's permeability, the isotherm and the storage climate. It is
also validated: the source reports a specific figure — **1 423 days at 25 °C** for its product in a
110 µm aluminium pouch at 5 g/100 g initial moisture, with **2–3× shorter** shelf life at 35 °C. A
published number is exactly what a validation target needs.

**Open item:** the printed grouping of the denominator must be confirmed against the source
(`OPEN_QUESTIONS.md` Q-01). The extracted text renders the term as `(Pc·A)/(Ws·Po/S)`, but the
parenthesisation of `P_o/S` needs visual confirmation before the implementation is locked. Until then
the model is implemented and asserted only for direction and order of magnitude (V-3, partial).

## 5. Multi-commodity degradation thresholds (S-15, Grade A)

Closing the gap identified in limit L-3 and `OPEN_QUESTIONS.md` Q-03, the parameters below (derived from **Salame 1986, Morris 1987, Robertson 2012, and Labuza & Altunakar 2007**) provide measured critical limits across processed food categories.

### 5.1 Critical moisture content ($M_c$) and critical water activity ($a_{w,c}$)

| Commodity Category | Typical $X_i$ (g/100 g) | Critical $a_{w,c}$ | Critical $M_c$ (g/100 g) | Primary Failure Mode | Source Citation |
|---|---|---|---|---|---|
| **Potato Chips / Fried Namkeen** | 1.5 – 2.0 | **0.40** | **3.5 – 4.0** | Loss of crispness, accelerated rancidity | Labuza 2007, Robertson Ch. 14 |
| **Biscuits / Crackers** | 2.5 – 3.0 | **0.50** | **5.5 – 6.5** | Sogginess, structural softening | Robertson Ch. 14 |
| **Whole Milk Powder** | 2.5 – 3.2 | **0.45** | **6.0 – 6.5** | Caking, lactose crystallization, off-flavor | Labuza 2007 |
| **Ground Roasted Coffee** | 2.0 – 3.0 | **0.45** | **5.0** | Loss of volatile aromatics, staling | Robertson Ch. 14 |
| **Ground Spices (Turmeric, Chilli)** | 8.0 – 10.0 | **0.60** | **12.5 – 13.5** | Caking, color fading, microbial boundary | Labuza 2007 |
| **Roasted Peanuts / Cashews** | 1.8 – 2.5 | **0.45** | **4.2 – 4.8** | Texture loss, lipid auto-oxidation | Robertson Ch. 14 |

### 5.2 Maximum permissible oxygen absorption ($[O_2]_{max}$)

The maximum cumulative oxygen ingress a food product can absorb before sensory rejection or lipid rancidity sets in (expressed in parts per million: mg O₂ per kg product):

| Commodity Category | Maximum $[O_2]_{max}$ (ppm or mg/kg) | Primary Degradation Mechanism | Required Barrier Class |
|---|---|---|---|
| **Whole Milk Powder / Infant Formula** | **2 – 5** | Auto-oxidation of unsaturated dairy lipids | Ultra-High Barrier (Al foil laminate / Met-PET) |
| **Ground Roasted Coffee** | **3 – 5** | Oxidation of delicate volatile aromatic sulfur compounds | Ultra-High Barrier (Al foil laminate / Met-PET) |
| **Potato Chips / Fried Snacks** | **10 – 15** | Hexanal formation from fried vegetable oils | High Barrier (Met-PET or Met-BOPP / EVOH) |
| **Tomato Puree / Ketchup** | **8 – 20** | Lycopene degradation and browning | High Barrier |
| **Roasted Nuts / Peanut Butter** | **30 – 100** | Rancidity in oleic/linoleic fatty acids | Moderate Barrier (PET / HDPE) |
| **Dried Fruits / Grains** | **50 – 150** | Enzymatic browning, insect respiration | Moderate-to-Low Barrier (LDPE / BOPP) |

**Engineering Value for the Recommendation Algorithm:**
1. **Deterministic Failure Mode Selection**: A high-fat, high-moisture snack (e.g. fried namkeen) compares $t_{\text{shelf,O}_2}$ against $t_{\text{shelf,moisture}}$. The smaller value determines the binding constraint (`BINDING_FAILURE_MODE = 'MOISTURE'` or `'OXIDATION'`).
2. **Elimination of Arbitrary Assumptions**: Instead of hardcoding 75 mg/kg for all products, the engine uses the verified category tolerance from §5.2.

## 6. Data-entry rules for the commodity store

| Rule | Reason |
|---|---|
| Store `basis` on every commodity property (`MEASURED` / `LITERATURE` / `USER_SUPPLIED` / `ESTIMATED`) | The three are not interchangeable and must never look alike (`DATA_MODEL.md` §3) |
| Store the variety where the source names one | The guava study's parameters belong to `cv. Baruipur` |
| Store `a_w` alongside any moisture content that depends on it | A critical moisture without its `a_w` is not usable |
| Store the sorption model's validity range with the model | Prevents `R-09` becoming a silent extrapolation |
| Never enter a class average as if it were the commodity's value | `ADR/0004` |
| Record the composition basis | Per 100 g edible portion is not the same as per package |
| Record who entered it and when | A wrong published value is corrected at the source, not patched per commodity |
