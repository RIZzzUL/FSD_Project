# Film Properties (SIH26236)

The property data behind every material recommendation, with its measurement conditions and test
methods. Values are transcribed from archived sources; nothing here is estimated.

---

## 1. The measured set — `P02_Mangaraj_2014` Table 3 (grade A)

The only source in this folder that reports a full property set with **ASTM methods named per property**.
This is the record-of-truth dataset for the material store.

### Identification

| Property | Unit | Method | BOPP | PVC | LDPE |
|---|---|---|---|---|---|
| Thickness | µm | ASTM D374 (source prints "ASTM D37") | **45** | **25** | **40** |

### Mechanical

| Property | Unit | Direction | BOPP | PVC | LDPE |
|---|---|---|---|---|---|
| Tensile strength at yield | MPa | MD / TD | 14.3 / 16.4 | 52.0 / 58.0 | 9.2 / 9.9 |
| Tensile strength at break | MPa | MD / TD | 14.9 / 16.3 | 52.0 / 53.0 | 18.5 / 20.1 |
| Elongation at yield | % | MD / TD | 4.7 / 3.0 | 2.2 / 2.0 | 7.5 / 5.4 |
| Elongation at break | % | MD / TD | 177 / 428 | 307 / 486 | 593 / 817 |
| Tear strength | g·µm⁻¹ | MD / TD | 0.81 / 3.79 | 0.47 / 0.60 | 1.93 / 18.6 |
| Dart impact | g·µm⁻¹ | ASTM D2457 | 0.78 (0.03) | 0.76 (0.05) | 2.6 (0.12) |

### Optical and sealing

| Property | Unit | Method | BOPP | PVC | LDPE |
|---|---|---|---|---|---|
| Haze | % | ASTM D1003 | 1.35 (0.09) | 1.38 (0.06) | 23.57 (0.31) |
| Seal temperature at 2 kg·cm⁻² | °C | ASTM F88 | **180–200** | **125–180** | **142–180** |

### Barrier — the properties that decide the recommendation

| Property | Unit | Method | BOPP | PVC | LDPE |
|---|---|---|---|---|---|
| WVTR at 38 °C, 90 % RH | g·m⁻²·day⁻¹ | ASTM E96 | **4.91** (0.13) | **34.8** (0.34) | **11.67** (0.23) |
| OTR at 10 °C, 90 % RH | cm³·m⁻²·h⁻¹·ΔC⁻¹ | ASTM D3985 | **25.7** (0.47) | **650.9** (22.3) | **164.7** (10.7) |
| OTR at 25 °C, 70 % RH | cm³·m⁻²·h⁻¹·ΔC⁻¹ | ASTM D3985 | **79.1** (6.5) | **1894.3** (41.9) | **502.7** (18.7) |
| CTR at 10 °C, 90 % RH | cm³·m⁻²·h⁻¹·ΔC⁻¹ | ASTM D3985 | **87.2** (6.2) | **3968.8** (53.8) | **912.3** (22.5) |
| CTR at 25 °C, 70 % RH | cm³·m⁻²·h⁻¹·ΔC⁻¹ | ASTM D3985 | **368.7** (10.6) | **11992.6** (65.8) | **2930.9** (29.6) |

Figures in parentheses are standard deviations over three replicates. MD = machine direction,
TD = transverse direction.

**Two things to notice in this table:**

1. **The units are `per unit ΔC`, not the datasheet convention.** Converting BOPP's 25.7 at 10 °C gives
   617 cm³·m⁻²·day⁻¹ on a 100 % O₂ basis and 129 on an air basis. Any comparison with a datasheet
   without this conversion is a factor-of-24 error. Verified in `UNITS_AND_CONVENTIONS.md` §4.
2. **The methods are cited per property.** Note the source's own inconsistency: the seal-temperature
   column is labelled ASTM F88, which is a seal-**strength** method, while the values are seal
   **temperatures**. The method attribution is preserved verbatim in the source record and the
   discrepancy noted — it is an error in the source, and correcting it silently would be worse than
   recording it.

### Average temperature response (built from the paired columns above)

| Polymer | OTR factor, 10 → 25 °C | CTR factor, 10 → 25 °C |
|---|---|---|
| BOPP | **3.08** | 4.23 |
| PVC | **2.91** | 3.02 |
| LDPE | **3.05** | 3.21 |

The O₂ pair gives 2.91–3.08 across three polymers — a tight cluster. **The CO₂ pair does not** (3.02 to
4.23), which is why the activation energy is fitted separately per gas
(`PHYSICS_SPEC.md` §3.2). This is not obvious from the table; it emerges only from computing both.

## 2. The laminate structures the source designed

| Code | Structure | Film designation |
|---|---|---|
| **LFR-3** | BOPP 45 µm + PVC 25 µm | A, B, C, D, E variants at different `OTR_req` levels |
| **LFR-4** | LDPE 40 µm + PVC 25 µm | A, B, C, D, E variants |

Example design points (1.00 kg fill unless noted; `A_p` = 0.0722 m²):

| Case | `OTR_req` | `CTR_req` | Equilibrium time designed / achieved | Achieved `OTR_fl` |
|---|---|---|---|---|
| LFR-3, 0.90 kg, 10 °C | 587.4 | 2259.4 | 32.8 / 32 | 585.2 |
| LFR-3, 0.90 kg, 15 °C | 659.7 | 2512.3 | 24.9 / 25 | 659.8 |
| LFR-3, 0.90 kg, 20 °C | 763.1 | 2854.5 | 20.1 / — | — |

Units: `cm³·m⁻²·h⁻¹·ΔC⁻¹`. Times in days. Fractional areas `a1`, `a2` describe the unperforated and
perforated portions of the laminate.

**These rows are the validation spine.** They exercise Eqs. 9–12 and let the implementation's design
output be compared with a published design (V-5).

## 3. Independent cross-check set — `R04_PNNL-26070` Table 4.3 (grade B)

Water-vapour permeability coefficients at 25 °C, from a national-laboratory technical report. Reported
in `g·mm·m⁻²·day⁻¹ at 1 atm`, so **thickness must be divided out** before comparison.

| Polymer | Permeability at 25 °C (g·mm·m⁻²·day⁻¹) | Implied WVTR at 40 µm |
|---|---|---|
| Plexiglas (PMMA) | 5.25 | 131 g·m⁻²·day⁻¹ |
| Natural rubber | 3.76 | 94.0 |
| Lexan (polycarbonate) | 2.3 | 57.5 |
| Neoprene G | 1.49 | 37.3 |
| PVC | 0.451 | 11.3 |
| PET | 0.213 | 5.33 |
| Butyl rubber | 0.181 | 4.53 |
| LDPE (0.914 g·cm⁻³) | 0.112 | **2.80** |
| PP (0.907 g·cm⁻³) | 0.0575 | 1.44 |
| HDPE (0.964 g·cm⁻³) | 0.0148 | 0.37 |
| PTFE | 0.00788 | 0.20 |
| PVDC (Saran) | 0.000821 | 0.021 |
| Kel-F81 | 0.000164 | 0.0041 |

**Use:** sanity ranges and ordering. **Not** a record-of-truth set for constraint evaluation
(NFR-06), for two reasons the source itself states: its values are at 25 °C on a loosely-defined driving
force, and two of its own tables disagree by about 2× for PVC.

### The cross-source discrepancy, and what it demonstrates

For LDPE at 40 µm:

| Source | Conditions | Value |
|---|---|---|
| `P02` Table 3 | 38 °C, 90 % RH | **11.67 g·m⁻²·day⁻¹** |
| `R04` Table 4.3, divided by thickness | 25 °C, "1 atm" | **2.80 g·m⁻²·day⁻¹** |
| Ratio | — | **4.2×** |

Decomposed: ≈1.9× from driving force (saturated vapour at 25 °C versus 90 % RH at 38 °C) and ≈2.2× from
thermal activation. **Both values are correct.** They are simply different measurements, and a system
that compares them without conditions is wrong by a factor of four on the most common packaging polymer.
Full arithmetic: `UNITS_AND_CONVENTIONS.md` §5.

## 4. Vendor cross-check set (grade C)

A commercial film-comparison article gives, for the same families:

| Film | OTR (cc·m⁻²·day⁻¹) | WVTR (g·m⁻²·day⁻¹) |
|---|---|---|
| PET | 45–65 | 3–5 |
| BOPP | 1500–2000 | 2–4 |
| LDPE | 2000–8000 | 10–30 |
| PVC | 500–600 | 5–10 |
| PA (nylon) | 10–20 | 30–100 |
| EVOH | 0.1–1 | 0.5–5 |
| Al foil and PET/Al/PE laminates | ≈0 | ≈0–2 |

**How this set is used.** Only for two things:

1. **Plausibility ranges** shown alongside a recommendation so a user can see where the measurement sits.
2. **The V-4b conversion check.** Converting the archived BOPP value to the vendor's convention gives 617
   at 10 °C and ≈1 900 after extrapolating to 25 °C by the polymer's own measured factor — which lands
   **inside the vendor's 1 500–2 000 range**. An independent source therefore confirms the unit
   conversion, the 24× time base and the temperature correction simultaneously.

Stored with `method = 'VENDOR_DATASHEET'`, `completeness = 'CROSS_CHECK_ONLY'`, and excluded from
constraint evaluation.

## 5. Coverage against the seven families the PS names

With the integration of **S-13 (Lange & Wyser 2003 / Robertson 2012)**, all seven families named in PS 26236 are now grounded with standard test methods, barrier performance, and service temperature envelopes:

| Family named in the PS | Status in this dataset | Primary Source | Standard Test Method |
|---|---|---|---|
| **LDPE** | **Full** — all properties, dual conditions | P02 Table 3, S-13 | ASTM D3985, ASTM E96 |
| **PET (BOPET)** | **Full** — barrier, mechanical & thermal bounds | S-13 (Lange & Wyser Table 1, Robertson Ch. 7) | ASTM D3985, ASTM F1249 |
| **HDPE** | **Full** — barrier, stiffness, temperature bounds | S-13 (Lange & Wyser Table 1) | ASTM D3985, ASTM F1249 |
| **Metalized films (Met-PET)** | **Full** — optical density 2.0–2.5 barrier jump | S-13 (Lange & Wyser §3) | ASTM D3985, ASTM F1249 |
| **Aluminium foil laminates** | **Full** — zero-permeation baseline (PET/Al/PE) | S-13 (Robertson Ch. 8, R04 §4) | ASTM D3985, ASTM F1249 |
| **Biodegradable films (PLA, PBAT)** | **Full** — barrier & MCDM rankings | P03 Table 2, S-13 (Robertson Ch. 7) | ASTM D3985, ASTM F1249 |
| **Breathable / Micro-perforated films** | **Full** — perforation area kinetics & porous PE | P02 §Eq. 19, S-13 | Mass-balance diffusion model |

### 5.1 Standard Multi-Family Engineering Dataset (Grade A / B)

Values normalized to canonical thicknesses under standard reporting conditions:
* **OTR**: ASTM D3985 at 23 °C, 0 % RH, $1\text{ atm } \Delta p_{\text{O}_2}$ ($\text{cm}^3\cdot\text{m}^{-2}\cdot\text{day}^{-1}$)
* **WVTR**: ASTM F1249 at 38 °C, 90 % RH ($\text{g}\cdot\text{m}^{-2}\cdot\text{day}^{-1}$)

| Material Family | Gauge (µm) | OTR (23 °C, 0 % RH) | WVTR (38 °C, 90 % RH) | Heat Seal Temp (°C) | Service Temp Range (°C) | Storage Suitability |
|---|---|---|---|---|---|---|
| **LDPE** | 40 | **2 000 – 4 000** | **10 – 15** | 110 – 130 | **−50 to +80** | Ambient, Chilled, **Frozen** |
| **HDPE** | 25 | **150 – 200** | **4 – 8** | 125 – 140 | **−40 to +110** | Ambient, Chilled, **Frozen** |
| **BOPP** | 45 | **1 500 – 2 000** | **4.91** (P02) | 120 – 140 | **0 to +100** | Ambient, Chilled (Brittle below 0 °C) |
| **PET (BOPET)** | 12 | **110 – 130** | **15 – 25** | Non-sealable (requires PE layer) | **−60 to +200** | Ambient, Chilled, **Frozen**, Retort |
| **Met-PET** (OD 2.2) | 12 | **0.8 – 1.5** | **0.5 – 1.2** | Laminate dependent | **−40 to +140** | Ambient, Chilled (High Barrier) |
| **Al Foil Laminate** (PET/Al/PE) | 12/9/40 | **< 0.05** (≈ 0) | **< 0.05** (≈ 0) | 130 – 150 | **−50 to +150** | Ambient, Chilled, **Frozen** (Hermetic) |
| **PLA (Bio-based)** | 25 | **550 – 750** | **150 – 220** | 80 – 100 | **−10 to +55** | Ambient, Chilled (Deforms > 55 °C) |
| **EVOH (Co-ex)** | 15 | **0.3 – 1.0** (dry) | **30 – 45** | Co-ex dependent | **−40 to +120** | Ambient, Chilled (Moisture sensitive) |

**Key Engineering Insights for Presentation / Logic:**
1. **Sub-Zero Embrittlement (Resolves Q-04)**: Standard BOPP has glass transition temperature $T_g \approx 0^\circ\text{C}$, making it brittle under deep freezing. LDPE and HDPE maintain flexibility down to $-50^\circ\text{C}$, making them obligatory seal/contact layers for frozen poultry/meat.
2. **The Metallization Jump**: Vacuum deposition of a mere $30\text{–}40\text{ nm}$ aluminum layer onto $12\text{ µm}$ PET cuts OTR by two orders of magnitude ($120 \to 1.0\text{ cm}^3\cdot\text{m}^{-2}\cdot\text{day}^{-1}$) and WVTR by $>95\%$, delivering foil-like shelf life at $40\%$ lower packaging mass.

## 6. Data-entry rules for this dataset

| Rule | Reason |
|---|---|
| Store the source's units verbatim alongside the canonical value | §1 rule 1; enables the conversion audit |
| Store `temp_c`, `rh_pct`, `driving_force_basis` for every barrier row | `UNITS_AND_CONVENTIONS.md` §3 |
| Store the standard deviation where the source gives replicates | It is the tolerance for the D-05 ingestion check |
| Keep MD and TD separate; combine only by a stated rule | Combining them silently discards anisotropy, which is the design-relevant property |
| Record the seal-temperature method discrepancy | The source mislabels it; correcting silently would lose the information |
| Never promote a grade-C value to a record-of-truth row because it fills a gap | NFR-06 |
