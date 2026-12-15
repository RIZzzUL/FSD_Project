# Glossary

Definitions as used **in this folder**, not general dictionary definitions. Where a term has a specific
meaning deriving from an archived source, the source is named.

---

## Barrier and permeation

| Term | Meaning here |
|---|---|
| **Permeant** | The substance diffusing through a film. For this project: oxygen, carbon dioxide, water vapour. |
| **Permeability (P)** | Material property combining solubility and diffusivity. Depends on the permeant, the polymer, and temperature. Units vary wildly — see `UNITS_AND_CONVENTIONS.md`. |
| **Permeance** | Permeability divided by thickness. The property of a specific film at a specific thickness, rather than of the material. |
| **Transmission rate** | The measured flux through a specific film area in a specific time: mass or volume per area per time. What a datasheet usually reports. |
| **OTR** | Oxygen transmission rate. Volume of O₂ per area per time through a film, at stated temperature, RH, and oxygen partial-pressure difference. |
| **WVTR** | Water vapour transmission rate. **Mass** of water per area per time. Also called MVTR (moisture vapour transmission rate) in `R04_PNNL-26070`. |
| **CTR** | Carbon dioxide transmission rate. Needed for MAP design; less commonly quoted on datasheets than OTR. |
| **GTR** | Gas transmission rate — generic term covering OTR and CTR together. Used in `P02_Mangaraj_2014` as `GTR = GTR_p·exp(−Ea/RT)`. |
| **ΔC** | Concentration (strictly, volume-fraction) driving force across the film. `P02_Mangaraj_2014` reports OTR and CTR in units of `cm³·m⁻²·h⁻¹·ΔC⁻¹`, i.e. per unit volume-fraction difference. **Not** the same convention as OTR quoted at 100 % O₂. |
| **STP** | Standard temperature and pressure, used to convert a gas **volume** to an equivalent mass. `P06_AMETEK_MOCON` converts 2.25 mg O₂ to 1.58 cc at STP. |
| **Driving force** | The partial-pressure difference across the film. Two values with identical units but different driving forces are not comparable. This is the single most common error this project's units policy exists to prevent. |
| **ASTM D3985** | Standard test method for oxygen transmission rate through plastic film, using a coulometric sensor. Method of record for OTR in this project. |
| **ASTM F1249** | Standard test method for water vapour transmission rate through plastic film, using a modulated infrared sensor. Method of record for WVTR. |
| **ASTM E96** | Standard test methods for water vapour transmission of materials (gravimetric cup methods). Method cited for the WVTR values in `P02_Mangaraj_2014` Table 3. |
| **ASTM D1434** | Standard test method for determining gas permeability of plastic film and sheeting. |
| **ASTM F88** | Standard test method for seal strength of flexible barrier materials. Source of the seal-temperature values in `P02_Mangaraj_2014` Table 3. |
| **ASTM D1003 / D2457 / D374** | Haze / specular gloss / solid-plastics thickness, per `P02_Mangaraj_2014` Table 3. |
| **ISO 15105** | International equivalent for gas-transmission-rate determination of plastics — film and sheeting. |
| **Pinhole** | A microscopic defect that bypasses the barrier entirely. `R04_PNNL-26070` records that a leak equivalent to 1 ppm water vapour gives a permeation rate of 0.01 g·m⁻²·d⁻¹, which can dominate a good barrier film. |

## Food stability

| Term | Meaning here |
|---|---|
| **a_w** | Water activity: the ratio of water vapour pressure above the food to that above pure water at the same temperature. Dimensionless, 0–1. Controlling variable for microbial and chemical stability. |
| **Critical a_w** | The a_w above which the product becomes unstable. Commonly two thresholds matter: ~0.6 for microbiological stability, and product-specific values for texture (crispness) and chemical reaction rates. |
| **Critical moisture content** | The product moisture content corresponding to the critical a_w. `R03_Gichau_2020` measured **7.5 %** at a_w = 0.6 for an amaranth–sorghum complementary food. |
| **Sorption isotherm** | The equilibrium relationship between product moisture content and a_w at a fixed temperature. Its **slope** between the initial and critical moisture content appears in the Heiss–Eichner shelf-life model. |
| **Monolayer moisture content** | The moisture content corresponding to a complete single layer of bound water on the sorbent surface. Reports as 2.88–3.15 g/100 g (BET) or 2.90–3.24 g/100 g (GAB) for the Gichau product over 25–35 °C. |
| **Isosteric heat of sorption** | Energy released on sorption at constant moisture content. Gichau reports 16.1 to 2.6 kJ·mol⁻¹ across 2–8 g water/100 g dry solids. |
| **Heiss–Eichner model** | Shelf-life model combining the isotherm, package permeability, package geometry and product mass to predict time to reach the critical moisture content. Formula and variables in `FOOD_PROPERTIES.md` §4. |
| **Allowable gain** | (Critical moisture − initial moisture) × product mass. The budget of water the product may absorb before failure. |
| **Oxidation-limited shelf life** | Shelf life limited by oxygen uptake. Basis of the `P06_AMETEK_MOCON` correlation. |
| **Moisture-limited shelf life** | Shelf life limited by moisture gain (dry/crisp products) or moisture loss (fresh produce, bakery). Basis of the Heiss–Eichner model. |
| **Respiratory quotient (RQ)** | Moles CO₂ evolved ÷ moles O₂ consumed. Values near 1.0 indicate carbohydrate respiration; Gichau/Mangaraj use the equilibrium value `RQ_eq` in the MAP design equations. |
| **Respiration rate (R_O₂, R_CO₂)** | O₂ consumed and CO₂ evolved per kg of produce per hour. Temperature- and atmosphere-dependent. Range for `P02_Mangaraj_2014`: 14.5 down to 2.3, and 13.0 down to 1.8, cc·kg⁻¹·h⁻¹, as O₂ falls from 21 % to 4 %. |

## Packaging systems

| Term | Meaning here |
|---|---|
| **MAP** | Modified atmosphere packaging — a package whose internal gas composition differs from air, achieved passively (produce respiration plus film permeation) or actively (gas flushing). |
| **Passive MAP** | The package reaches its atmosphere only through respiration and permeation. The system modelled by `P02_Mangaraj_2014`. No gas is added at sealing. |
| **Active MAP** | The package is flushed with a chosen gas mixture at sealing, e.g. 5 % O₂ with 4 % CO₂ balanced with nitrogen, per `P02_Mangaraj_2014`. |
| **Equilibrium / dynamic equilibrium** | The state where respiration rate equals permeation rate, so in-package O₂ and CO₂ stop changing. The design target. |
| **Equilibrium time (t_eq)** | Time from sealing to dynamic equilibrium. `P02_Mangaraj_2014` predicts 24 h and measures 26 h at 10 °C for a 1.00 kg fill. |
| **Transient state** | The period before equilibrium, during which in-package concentrations change continuously. |
| **Fill weight (W_p)** | Product mass in the package. Design variable. |
| **Free volume (V_f)** | Headspace volume in the package. Design variable; `P02_Mangaraj_2014` uses 618 ml at 1.00 kg fill and 740 ml at 0.90 kg. |
| **W_p : A_p ratio** | Product mass to film area. The practical design shortcut. `P02_Mangaraj_2014` reports an optimal range of **12.47–15.23** kg·m⁻² for guava. |
| **Perforation / micro-perforation** | Deliberate holes in the film that raise gas transmission without changing the polymer. Designed by removed disc area, `P02_Mangaraj_2014` Eq. 19. |
| **LFR-3 / LFR-4** | The two laminates designed in `P02_Mangaraj_2014`: LFR-3 = BOPP 45 µm + PVC 25 µm; LFR-4 = LDPE 40 µm + PVC 25 µm. |
| **BOPP / LDPE / HDPE / PET / PVC / PP / PVDC / EVOH / PLA / PHA / PHB / PBS / PBAT / PCL** | Polymer families named in the archived sources. Property data and where each appears: `FILM_PROPERTIES.md`. |
| **Breathable film** | A film with intentional, controlled gas transmission high enough for respiring produce. In the archived sources this is realised by perforation or by a low-barrier polymer, not by a separately characterised product class. |

## Decision methods

| Term | Meaning here |
|---|---|
| **MCDM** | Multi-criteria decision-making — choosing among alternatives scored on several conflicting criteria. |
| **Criterion** | An attribute used to rank alternatives. `P03_Mahajan_2023` splits them into primary criteria (PC) and secondary criteria (SC). |
| **Beneficial criterion** | A criterion where a higher value is better (barrier rating, tensile strength). |
| **Non-beneficial criterion** | A criterion where a lower value is better (cost). |
| **Normalization** | Rescaling criteria to a common range before aggregation. The choice changes the ranking; `P03_Mahajan_2023` cites 31 published methods. |
| **WSM** | Weighted sum method. `p_i = Σ w_k·n_ik`. Oldest and simplest; highest `p_i` ranks first. |
| **WPM** | Weighted product method. `q_i = Π n_ik^{w_k}`. Higher is better. |
| **WASPAS** | Weighted aggregated sum product assessment. `Q_i = (p_i + q_i)/2`. |
| **TOPSIS** | Technique for order of preference by similarity to ideal solution. Ranks by Euclidean distance from the best and worst ideal solutions. |
| **DoM** | Degree of membership — the aggregation method used to combine several MCDM rankings into one, weighted by how often each alternative occupies each rank position. |
| **EW-PC** | Equal weights to primary criteria: `w_j = 1/N_PC`, then split equally among that criterion's secondary criteria. The baseline weighting in `P03_Mahajan_2023`. |
| **Entropy method** | Objective weighting method deriving weights from the dispersion of each criterion's values. |
| **CRITIC** | Criteria importance through inter-criteria correlation — objective weighting using both contrast and conflict between criteria. |
| **MCC** | Most critical criterion — per Triantaphyllou, the criterion for which the smallest weight change alters the ranking. `P03_Mahajan_2023` finds this is WVPR. |
| **Criticality degree (D′_k)** | The minimum percentage change in a criterion's weight that changes the ranking. 14.1 % for WVPR in `P03_Mahajan_2023`. |
| **SCC** | Sensitivity coefficient of a criterion, `1/D′_k`. Larger means more sensitive. |
| **Rank reversal** | A ranking change caused by a change in method or weighting rather than by new data. The phenomenon the sensitivity analysis exists to detect. |
| **Rule-and-constraint engine** | The alternative to MCDM used in `P01_Sanyang_Sapuan_2015`: if–then rules filter candidates against specifications, and a score ranks the survivors. |
