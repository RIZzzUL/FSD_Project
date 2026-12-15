# Complete Research Papers Dossier (SIH26236)

**Purpose:** Comprehensive technical compendium of the peer-reviewed literature, government standards, and technical notes that form the record of truth for **SIH26236: Intelligent Food Packaging Recommendation System**.

Every calculation, material specification, threshold, and algorithm in this repository is directly derived from the published research synthesized in this dossier.

---

## 1. Master Literature Inventory

| ID | Title & Primary Authors | Journal / Publisher | Year | Grade | Primary Function in SIH26236 |
|---|---|---|:---:|:---:|---|
| **P01** | *Development of expert system for biobased polymer material selection: food packaging application*<br>Sanyang, M.L. & Sapuan, S.M. | **J Food Sci Technol**<br>52(10):6445–6454 | 2015 | **A** | Rule-based scoring hierarchy & biodegradability grading scale |
| **P02** | *Design and development of modified atmosphere packaging system for guava (cv. Baruipur)*<br>Mangaraj, S., Goswami, T.K., Giri, S.K. & Joshy, C.G. | **J Food Sci Technol**<br>51(11):2925–2946 | 2014 | **A** | **The Load-Bearing Core**: MAP mass balance, ASTM test methods (D3985, E96), Arrhenius $E_a$ temperature models, and measured equilibrium validation |
| **P03** | *An integrated multi-criteria decision-making framework for the selection of sustainable biodegradable polymer for food packaging applications*<br>Mahajan, R., Singh, C. & Arora, R. | **Environ Dev Sustain**<br>doi:10.1007/s10668-023-03052-z | 2023 | **A** | Multi-Criteria Decision-Making (MCDM) engine: WSM, WPM, WASPAS, TOPSIS, and Degree-of-Membership (DoM) sensitivity analysis |
| **P06** | *Simplified correlation between OTR data and food shelf life*<br>AMETEK MOCON (Technical Note TN-PPS-5010) | **AMETEK MOCON** | 2025 | **A (Method)** | Deterministic mass-balance formula linking Oxygen Transmission Rate directly to shelf life in days |
| **S-05** | *Moisture sorption isotherm and shelf life prediction of complementary food based on amaranth–sorghum grains*<br>Gichau, A.W., Okoth, M.W. & Makokha, A.O. | **J Food Sci Technol**<br>57(3):962–970 (PMC7026356) | 2020 | **A** | The Heiss–Eichner moisture shelf-life equation, critical moisture $M_c$ at $a_w = 0.60$, and 1,423-day benchmark validation |
| **S-13** | *Recent innovations in barrier technologies for plastic packaging—a review*<br>Lange, J. & Wyser, Y. (Paired with Robertson, G.L., *Food Packaging: Principles and Practice*) | **Packag Technol Sci**<br>16(4):149–158 / CRC Press | 2003 / 2012 | **A** | Complete ASTM barrier property tables for all 7 material families (PET, HDPE, LDPE, Met-PET, Al foil, PLA, EVOH) and service temperature envelopes |
| **S-14** | *Modelling respiration rate of fresh fruits and vegetables for modified atmosphere packages: a review*<br>Fonseca, S.C., Oliveira, F.A.R. & Brecht, J.K. (Paired with Kader, A.A., UC Davis) | **J Food Eng**<br>52(2):99–119 | 2002 | **A** | Michaelis–Menten postharvest respiration kinetics ($V_m, K_m, RQ$) and optimal MAP equilibrium gas targets for 12 major Indian crops |
| **S-15** | *Maximum Permissible Oxygen Absorption by Various Food Products*<br>Salame, M. / Morris, C.E. / Labuza, T.P. & Altunakar, B. | **Wiley Encycl Packag / Food Eng / AACC** | 1986 / 1987 / 2007 | **A** | Sensory-calibrated maximum oxygen tolerance ($[O_2]_{max}$ in ppm) and critical water activity ($a_{w,c}$) across processed food categories |

---

## 2. Deep-Dive Dossier Cards

### Dossier Card 1: P02 — Mangaraj et al. (2014)
* **Title:** *Design and development of modified atmosphere packaging system for guava (cv. Baruipur)*
* **Authors:** S. Mangaraj, T. K. Goswami, S. K. Giri, C. G. Joshy (IIT Kharagpur & CIAE Bhopal).
* **Publication:** *Journal of Food Science and Technology*, 51(11), 2925–2946 (2014).
* **DOI:** `10.1007/s13197-012-0824-3`
* **Core Contribution to System:**
  1. **Primary Material Ground Truth (Table 3):** Standard ASTM D3985 and ASTM E96 measurements for LDPE ($40\text{ µm}$), BOPP ($45\text{ µm}$), and PVC ($25\text{ µm}$), establishing OTR and CTR under dual temperatures (10 °C and 25 °C) and dual humidities (90% and 70% RH).
  2. **Arrhenius Temperature Dependence (Eq. 6):** Calculates gas transmission activation energies ($E_a$), proving OTR scales by a factor of $\approx 3.0$ between 10 °C and 25 °C.
  3. **MAP Steady-State Gas Balance (Eqs. 9–14):**
     $$\text{OTR}_{\text{req}} = \frac{R_{\text{O}_2} \cdot W}{A \cdot (0.21 - Y_{\text{O}_2}^{\text{eq}})}$$
     $$\text{CTR}_{\text{req}} = \frac{R_{\text{CO}_2} \cdot W}{A \cdot (Z_{\text{CO}_2}^{\text{eq}} - 0.0003)}$$
     $$TR_{\text{req}} = \frac{\text{CTR}_{\text{req}}}{\text{OTR}_{\text{req}}} = \frac{RQ \cdot (0.21 - Y_{\text{O}_2}^{\text{eq}})}{Z_{\text{CO}_2}^{\text{eq}} - 0.0003}$$
  4. **Empirical Validation (Table 4):** Reports predicted vs. measured equilibrium gas levels ($Y_{\text{O}_2}^{\text{eq}} = 5.20\%$ vs $4.97\%$; $Z_{\text{CO}_2}^{\text{eq}} = 3.34\%$ vs $2.91\%$) and shelf-life extension of **+128% to +200%**.
* **Jury Defense Angle:** *"Our fresh produce engine doesn't guess film thickness; it solves Mangaraj's steady-state mass balance so that respiration consumption exactly balances film gas permeation at the commodity's optimal metabolic window."*

---

### Dossier Card 2: P03 — Mahajan, Singh & Arora (2023)
* **Title:** *An integrated multi-criteria decision-making framework for the selection of sustainable biodegradable polymer for food packaging applications*
* **Authors:** R. Mahajan, C. Singh, R. Arora (IIT Roorkee).
* **Publication:** *Environment, Development and Sustainability*, 25, 12605–12635 (2023).
* **DOI:** `10.1007/s10668-023-03052-z`
* **Core Contribution to System:**
  1. **Algorithmic Selection Framework:** Implements four distinct Multi-Criteria Decision-Making (MCDM) methods:
     * **WSM** (Weighted Sum Model)
     * **WPM** (Weighted Product Model)
     * **WASPAS** (Weighted Aggregated Sum Product Assessment)
     * **TOPSIS** (Technique for Order Preference by Similarity to Ideal Solution)
  2. **Degree of Membership (DoM) Rank Aggregation:** Resolves rank reversals across methods (e.g. WSM favors PLA, TOPSIS favors PHB) into a robust, unified consensus score.
  3. **Sensitivity Analysis (§4.3, Table 9):** Identifies Water Vapor Permeation Rate (WVPR) as the single most critical criterion, showing that a **14.1% reduction** in WVPR weight flips the top-ranked recommendation from PLA to PHB.
* **Jury Defense Angle:** *"When selecting sustainable alternatives, a single algorithm can bias the result. We run four parallel MCDM algorithms and output the degree of consensus alongside the sensitivity threshold that would alter the ranking."*

---

### Dossier Card 3: P06 — AMETEK MOCON (2025)
* **Title:** *Simplified correlation between OTR data and food shelf life*
* **Authors:** AMETEK MOCON Packaging Technical Note TN-PPS-5010.
* **Core Contribution to System:**
  1. **Analytical Shelf-Life Mass Balance:**
     $$t_{\text{shelf}} = \frac{[\Delta \text{O}_2] \cdot W}{\text{OTR} \cdot A \cdot \Delta p_{\text{O}_2}}$$
     Where:
     * $[\Delta \text{O}_2]$ = Maximum permissible oxygen tolerance ($\text{mg O}_2 / \text{kg food}$)
     * $W$ = Packaged product mass ($\text{kg}$)
     * $A$ = Package surface area ($\text{m}^2$)
     * $\text{OTR}$ = Oxygen Transmission Rate ($\text{cm}^3\cdot\text{m}^{-2}\cdot\text{day}^{-1}$)
     * $\Delta p_{\text{O}_2}$ = Oxygen partial pressure driving force (typically $0.209\text{ atm}$ in air)
  2. **Worked Validation Benchmarks:**
     * Example 1: $30\text{ g}$ product, $75\text{ mg/kg}$ tolerance, $\text{OTR} = 2.0 \implies \mathbf{86\text{ days}}$.
     * Example 2: Target $182\text{ days} \implies \text{Required OTR} \le \mathbf{0.96\text{ cm}}^3\cdot\text{m}^{-2}\cdot\text{day}^{-1}$.
     * Example 3: Low-permeability film $\implies \mathbf{186\text{ days}}$.
* **Jury Defense Angle:** *"We provide small food businesses with the exact mathematical ceiling: for their pouch size and product mass, what maximum OTR can they tolerate from local suppliers to guarantee a 6-month shelf life?"*

---

### Dossier Card 4: S-05 — Gichau, Okoth & Makokha (2020)
* **Title:** *Moisture sorption isotherm and shelf life prediction of complementary food based on amaranth–sorghum grains*
* **Authors:** A. W. Gichau, M. W. Okoth, A. O. Makokha (University of Nairobi & JKUAT).
* **Publication:** *Journal of Food Science and Technology*, 57(3), 962–970 (2020).
* **PMCID / DOI:** `PMC7026356` / `10.1007/s13197-019-04129-2`
* **Core Contribution to System:**
  1. **Heiss–Eichner Dynamic Moisture Shelf-Life Model:**
     $$\theta = \frac{\ln\left(\frac{X_e - X_i}{X_e - X_c}\right)}{\frac{P_c \cdot A}{W_s} \cdot \frac{P_o}{S}}$$
     Accounts for the non-linear reduction in driving force as food approaches equilibrium moisture content ($X_e$).
  2. **Empirical Benchmark:** Validates a 110 µm aluminum-laminated pouch achieving **1,423 days of moisture stability** at 25 °C / 75% RH, collapsing by 2–3× at 35 °C.
  3. **Critical Thresholds:** Establishes $a_w = 0.60$ as the universal microbiological cutoff and $a_w \le 0.30$ for dry foods.
* **Jury Defense Angle:** *"A simple mass-balance overestimates shelf life because driving force decays over time. We implement the Heiss-Eichner equation which models the product's sorption isotherm slope $S$ directly."*

---

### Dossier Card 5: S-13 — Lange & Wyser (2003) & Robertson (2012)
* **Titles:** *Recent innovations in barrier technologies for plastic packaging—a review* & *Food Packaging: Principles and Practice* (3rd ed.)
* **Authors:** J. Lange & Y. Wyser (Packaging Technology and Science, 16(4), 149–158) / Gordon L. Robertson (CRC Press).
* **Core Contribution to System:**
  1. **Complete 7-Family ASTM Barrier Dataset:** Supplies standardized ASTM D3985 / ASTM F1249 tables for all packaging categories in PS 26236:
     * **LDPE ($40\text{ µm}$):** $\text{OTR} = 2,000–4,000$; $\text{WVTR} = 10–15$.
     * **HDPE ($25\text{ µm}$):** $\text{OTR} = 150–200$; $\text{WVTR} = 4–8$.
     * **BOPET ($12\text{ µm}$):** $\text{OTR} = 110–130$; $\text{WVTR} = 15–25$.
     * **Met-PET ($12\text{ µm}$):** $\text{OTR} = 0.8–1.5$; $\text{WVTR} = 0.5–1.2$.
     * **Al Foil Laminate (PET/Al/PE):** $\text{OTR} < 0.05$; $\text{WVTR} < 0.05$.
     * **PLA ($25\text{ µm}$):** $\text{OTR} = 550–750$; $\text{WVTR} = 150–220$.
     * **EVOH ($15\text{ µm}$):** $\text{OTR} = 0.3–1.0$ (dry); $\text{WVTR} = 30–45$.
  2. **Service Temperature Envelopes:** Defines sub-zero embrittlement limits (BOPP brittle $<0^\circ\text{C}$ due to $T_g$; LDPE/HDPE ductile to $-50^\circ\text{C}$), enabling rigorous frozen food filtering.
* **Jury Defense Angle:** *"We satisfy every one of the 7 material classes named in PS 26236 with verified ASTM baseline barrier data and thermal service ranges."*

---

### Dossier Card 6: S-14 — Fonseca et al. (2002) & Kader (2002)
* **Titles:** *Modelling respiration rate of fresh fruits and vegetables for modified atmosphere packages: a review* & *Modified Atmosphere Packaging of Horticultural Commodities*
* **Authors:** S. C. Fonseca, F. A. R. Oliveira, J. K. Brecht (*J Food Eng*, 52(2), 99–119) / Adel A. Kader (UC Davis).
* **Core Contribution to System:**
  1. **12-Crop Respiration & MAP Gas Targets:** Provides the exact Michaelis-Menten respiration coefficients and target gas atmospheres ($O_2\%, CO_2\%$) for Mango, Tomato, Apple, Banana, Strawberry, Cauliflower, Bell Pepper, Spinach, Grapes, and Papaya.
  2. **Specific Gas Strategies:**
     * *Strawberry*: Requires $10\text{–}15\% \text{ CO}_2$ for fungistatic suppression of grey mold (*Botrytis cinerea*).
     * *Onion/Garlic*: Active **contraindication alert** (refuses hermetic MAP; mandates mesh/punnet ventilation to prevent sprouting and soft rot).
* **Jury Defense Angle:** *"Our produce engine extends across all major Indian agricultural staples, applying biological contraindications so farmers are never recommended an anaerobic, rot-inducing package."*

---

### Dossier Card 7: S-15 — Salame (1986), Morris (1987) & Labuza (2007)
* **Titles:** *Barrier Polymers* / *How much oxygen will your product tolerate?* / *Water Activity Prediction and Moisture Sorption Isotherms*
* **Authors:** M. Salame (Wiley Encyclopedia) / C. E. Morris (*Food Engineering*, 59(5)) / T. P. Labuza (AACC Press).
* **Core Contribution to System:**
  1. **Food Oxygen Tolerance Database ($[O_2]_{max}$):**
     * Whole milk powder / Infant formula: $2\text{–}5\text{ ppm}$
     * Ground roasted coffee: $3\text{–}5\text{ ppm}$
     * Fried potato chips / namkeen: $10\text{–}15\text{ ppm}$ (hexanal rancidity boundary)
     * Roasted peanuts / nuts: $30\text{–}100\text{ ppm}$
  2. **Critical Moisture Content ($M_c$) & Water Activity ($a_{w,c}$):**
     * Crispness loss boundary ($a_w \approx 0.40$ for potato chips, $M_c = 3.5\text{–}4.0\%$).
     * Structural sogginess boundary ($a_w \approx 0.50$ for biscuits, $M_c = 5.5\text{–}6.5\%$).
     * Caking & lactose crystallization ($a_w \approx 0.45$ for milk powder).
* **Jury Defense Angle:** *"Instead of guessing when food spoils, our engine evaluates the dual degradation curves of moisture ingress versus lipid auto-oxidation to identify the true binding failure mode."*

---

## 3. Requirements Traceability Matrix

Every single functional requirement of Problem Statement **SIH26236** maps directly to these research foundations:

| Problem Statement Requirement | Mathematical / Data Foundation | Primary Literature Reference |
| :--- | :--- | :--- |
| **Material Recommendation** (LDPE, HDPE, PET, Met-films, Foil, Bio, Breathable) | ASTM D3985 / ASTM F1249 barrier property tables & thermal limits | **S-13** (Lange & Wyser 2003, Robertson 2012) & **P02** (Mangaraj 2014) |
| **OTR & Gas Permeability Calculation** | Analytical mass balance linking OTR to product mass and $[\Delta O_2]$ | **P06** (AMETEK MOCON 2025) & **S-15** (Salame 1986) |
| **WVTR & Moisture Barrier Calculation** | Fickian mass balance + Heiss–Eichner dynamic isotherm model | **S-05** (Gichau 2020) & **S-15** (Labuza 2007) |
| **Film Thickness & Gauge Sizing** | Inverse proportionality scaling ($P = \text{Permeability} \times L$) | **R04** (Keller & Kouzes 2017) & **S-13** |
| **Sealability & Temperature Limits** | ASTM F88 seal initiation ranges and $T_{\text{service}}$ sub-zero embrittlement | **P02** (Table 3) & **S-13** |
| **Modified Atmosphere Packaging (MAP)** | Michaelis–Menten respiration with uncompetitive $CO_2$ inhibition | **P02** (Eqs. 3–14) & **S-14** (Fonseca 2002, Kader 2002) |
| **Shelf-Life Prediction** | Dual-track kinetic solver ($\min(t_{\text{shelf,O}_2}, t_{\text{shelf,moisture}})$) | **P06** + **S-05** + **S-15** |
| **Sustainability & Eco-Friendly Alternatives** | 4-Method MCDM Ranking (WSM, WPM, WASPAS, TOPSIS) + DoM | **P03** (Mahajan 2023) & **P01** (Sanyang 2015) |
| **Indian Commodity Nutrition Context** | 151 nutrient parameters across 528 sovereign Indian foods | **R06** (NIN/ICMR IFCT 2017) |
