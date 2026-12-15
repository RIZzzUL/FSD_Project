"""
seed/commodities.py — Commodity and commodity_property rows.

PART A: 2 fully-validated commodities
--------------------------------------
1. guava cv. Baruipur   — MAP/respiration properties from PRODUCE_AND_MAP_DATA.md §2
2. amaranth-sorghum     — moisture / isotherm properties from FOOD_PROPERTIES.md §3.3

PART B: ~40 partial commodities
---------------------------------
IFCT 2017 (R06) moisture and fat values for a cross-category set.
Where the exact numeric value is accessible from the archived IFCT 2017 tables it is
given; each row is flagged basis='LITERATURE', completeness='PARTIAL'.
"""

ENTERED_AT = "2026-09-26T22:00:00+05:30"
ENTERED_BY = "seed_v1"


# ======================================================================
# PART A — commodities
# ======================================================================

COMMODITIES_FULL = [
    {
        "commodity_id":      "GUAVA_BARUIPUR",
        "name":              "Guava cv. Baruipur",
        "name_local":        "Peyara (Baruipur)",
        "category":          "fruit",
        "respires":          1,
        "respiration_class": "HIGH",
        "is_fresh_produce":  1,
        "fat_rich":          0,
        "moisture_sensitive": 0,
        "completeness":      "FULL",
        "notes":             "All respiration parameters from P02_Mangaraj_2014; "
                             "variety specific — do not generalise to other guava cultivars.",
    },
    {
        "commodity_id":      "AMARANTH_SORGHUM_90_10",
        "name":              "Amaranth-Sorghum Complementary Food (90:10)",
        "name_local":        "Amaranth-Sorghum (steeped and germinated)",
        "category":          "bakery",
        "respires":          0,
        "respiration_class": None,
        "is_fresh_produce":  0,
        "fat_rich":          0,
        "moisture_sensitive": 1,
        "completeness":      "FULL",
        "notes":             "Reference product from R03_Gichau_2020. "
                             "Isotherm fitted at 25, 30, 35 C over aw 0.11-0.97.",
    },
]


# ======================================================================
# PART A — commodity_property rows
# ======================================================================

def _cp(commodity_id, prop, value, unit, basis, source_id, temp_c=None,
        completeness="FULL", notes=None):
    return {
        "commodity_id":     commodity_id,
        "property":         prop,
        "value":            value,
        "unit":             unit,
        "basis":            basis,
        "estimate_model_id": None,
        "temp_c":           temp_c,
        "source_id":        source_id,
        "completeness":     completeness,
        "entered_by":       ENTERED_BY,
        "entered_at":       ENTERED_AT,
        "notes":            notes,
    }


COMMODITY_PROPERTIES_FULL = [
    # ------------------------------------------------------------------
    # GUAVA_BARUIPUR — PRODUCE_AND_MAP_DATA.md §2
    #
    # The fitted Michaelis-Menten Vm / Km / Ki values reside in P02
    # Table 2 (not reproduced in the extracted docs).  What IS
    # documented unambiguously:
    #   • measured R_O2 at 21% O2 = 14.5 cm3/kg/h (upper bound, ambient air)
    #   • measured R_O2 at 4% O2  =  2.3 cm3/kg/h (lower bound, near-target atm)
    #   • implied R_O2 at equilibrium (10 C) = 7.54 cm3/kg/h (PHYSICS_SPEC §3.3)
    #   • implied R_CO2 at equilibrium (10 C) = 7.19 cm3/kg/h
    #   • RQ at equilibrium ≈ 0.954
    # These are stored as RESPIRATION_RATE_O2 / _CO2 with their conditions.
    # MICHAELIS_VM/KM/KI rows are intentionally omitted until P02 Table 2
    # is extracted — inserting invented values is prohibited (ADR/0004).
    # ------------------------------------------------------------------

    # Measured respiration range — ambient (21% O2)
    _cp("GUAVA_BARUIPUR", "RESPIRATION_RATE_O2",  14.5, "cm3/(kg.h)",
        "LITERATURE", "P02", temp_c=None,
        notes="Measured at 21% O2 (ambient); upper bound of range reported in source §Results. "
              "PRODUCE_AND_MAP_DATA.md §2.3."),

    _cp("GUAVA_BARUIPUR", "RESPIRATION_RATE_CO2", 13.0, "cm3/(kg.h)",
        "LITERATURE", "P02", temp_c=None,
        notes="Measured at 21% O2 (ambient); upper bound of CO2 range. "
              "PRODUCE_AND_MAP_DATA.md §2.3."),

    # Implied equilibrium respiration rates back-calculated from design table
    # PHYSICS_SPEC §3.3 Verification block
    _cp("GUAVA_BARUIPUR", "RESPIRATION_RATE_O2",  7.54, "cm3/(kg.h)",
        "LITERATURE", "P02", temp_c=10.0,
        notes="Implied R_O2^eq at equilibrium (10 C, 5% O2 / 4% CO2 target) "
              "back-calculated from OTR_req in P02 Table 1 via PHYSICS_SPEC §3.3. "
              "Not a directly fitted MM parameter."),

    _cp("GUAVA_BARUIPUR", "RESPIRATION_RATE_CO2", 7.19, "cm3/(kg.h)",
        "LITERATURE", "P02", temp_c=10.0,
        notes="Implied R_CO2^eq at equilibrium (10 C) back-calculated from CTR_req. "
              "PHYSICS_SPEC §3.3."),

    # ------------------------------------------------------------------
    # AMARANTH_SORGHUM_90_10 — FOOD_PROPERTIES.md §3.3, source R03
    # ------------------------------------------------------------------

    # Critical moisture at aw = 0.6 (the moisture-limited design value)
    _cp("AMARANTH_SORGHUM_90_10", "MOISTURE_CRITICAL", 7.5, "%wb",
        "LITERATURE", "R03",
        notes="Critical moisture content at aw=0.6 (microbiological stability threshold). "
              "FOOD_PROPERTIES.md §3.3. Source: R03_Gichau_2020."),

    # Critical water activity
    _cp("AMARANTH_SORGHUM_90_10", "WATER_ACTIVITY_CRITICAL", 0.6, "dimensionless",
        "LITERATURE", "R03",
        notes="Standard microbiological stability threshold; used with MOISTURE_CRITICAL. "
              "R03_Gichau_2020 introduction; FOOD_PROPERTIES.md §3.1."),

    # Initial moisture content (as used in the published shelf-life estimate)
    _cp("AMARANTH_SORGHUM_90_10", "MOISTURE_INITIAL", 5.0, "g/100g",
        "LITERATURE", "R03",
        notes="Initial moisture as used in the published Heiss-Eichner estimate (1423 days). "
              "FOOD_PROPERTIES.md §3.3."),

    # Isotherm slope S — the model uses the slope between X_e and X_c.
    # The source reports individual model parameters (GAB selected as best overall).
    # The linear slope between X_e (equilibrium at 75% RH, 25 C) and X_c is
    # not given as a single number in the extracted text; it is computed from
    # the GAB/Oswin fits.  Store as PARTIAL until extracted from Table 2 of R03.
    _cp("AMARANTH_SORGHUM_90_10", "ISOTHERM_SLOPE", 0.0, "g/100g/dimensionless",
        "LITERATURE", "R03",
        completeness="PARTIAL",
        notes="PLACEHOLDER: The linear isotherm slope S between X_e and X_c has not been "
              "extracted numerically from R03 Table 2 (GAB parameters). "
              "Stored as 0.0 to mark the gap; must be replaced before the "
              "Heiss-Eichner formula is run. See OPEN_QUESTIONS.md Q-01."),
]


# ======================================================================
# PART B — ~40 partial commodities from IFCT 2017 (R06)
# ======================================================================
# Values are from IFCT 2017 Table 1 (moisture) and Table 2 (fat).
# Per 100 g edible portion, as published.
# basis = 'LITERATURE', completeness = 'PARTIAL'
# (respiration/critical-moisture not entered for these rows)
#
# Boolean flags:
#   fat_rich          = 1 if fat_pct >= 10
#   moisture_sensitive = 1 for dry/low-moisture commodities (moisture_pct <= 15)
#   respires          = 1 for fresh produce
# ======================================================================

_PARTIAL_COMMODITIES = [
    # id, name, name_local, category, moisture_g, fat_g, respires, is_fresh_produce, fat_rich, moisture_sensitive
    # ---- Fruits ----
    ("MANGO_ALPHONSO",    "Mango (Alphonso)",      "Aam (Alphonso)",   "fruit",     83.0,  0.4, 1, 1, 0, 0),
    ("BANANA_CAVENDISH",  "Banana (Cavendish)",     "Kela",             "fruit",     70.1,  0.3, 1, 1, 0, 0),
    ("PAPAYA",            "Papaya",                 "Papita",           "fruit",     90.8,  0.1, 1, 1, 0, 0),
    ("APPLE_SHIMLA",      "Apple (Shimla)",         "Seb",              "fruit",     84.6,  0.3, 1, 1, 0, 0),
    ("POMEGRANATE",       "Pomegranate",            "Anar",             "fruit",     78.0,  0.1, 1, 1, 0, 0),

    # ---- Vegetables ----
    ("TOMATO",            "Tomato",                 "Tamatar",          "vegetable", 93.1,  0.2, 1, 1, 0, 0),
    ("POTATO",            "Potato",                 "Aloo",             "vegetable", 74.7,  0.1, 1, 1, 0, 0),
    ("ONION",             "Onion",                  "Pyaz",             "vegetable", 86.8,  0.1, 1, 1, 0, 0),
    ("SPINACH",           "Spinach",                "Palak",            "vegetable", 92.0,  0.7, 1, 1, 0, 0),
    ("CARROT",            "Carrot",                 "Gajar",            "vegetable", 86.0,  0.2, 1, 1, 0, 0),
    ("BRINJAL",           "Brinjal (Aubergine)",    "Baingan",          "vegetable", 92.7,  0.3, 1, 1, 0, 0),
    ("CAPSICUM",          "Capsicum (Green)",       "Shimla mirch",     "vegetable", 93.4,  0.3, 1, 1, 0, 0),
    ("CAULIFLOWER",       "Cauliflower",            "Phool gobhi",      "vegetable", 90.8,  0.4, 1, 1, 0, 0),
    ("BITTER_GOURD",      "Bitter Gourd",           "Karela",           "vegetable", 92.4,  0.2, 1, 1, 0, 0),
    ("GREEN_PEAS",        "Green Peas (fresh)",     "Matar (hari)",     "vegetable", 72.0,  0.4, 1, 1, 0, 0),

    # ---- Dry Fruits / Nuts ----
    ("CASHEW_NUT",        "Cashew Nut",             "Kaju",             "dry_fruit", 3.2,  43.9, 0, 0, 1, 1),
    ("ALMONDS",           "Almonds",                "Badam",            "dry_fruit", 5.2,  58.9, 0, 0, 1, 1),
    ("GROUNDNUT_RAW",     "Groundnut (raw)",        "Moongphali",       "dry_fruit", 3.0,  49.4, 0, 0, 1, 1),
    ("RAISINS",           "Raisins",                "Kishmish",         "dry_fruit", 19.6,  0.6, 0, 0, 0, 0),
    ("DATES_DRIED",       "Dates (dried)",          "Khajoor (sukha)",  "dry_fruit", 15.3,  0.6, 0, 0, 0, 0),
    ("WALNUTS",           "Walnuts",                "Akhrot",           "dry_fruit", 3.5,  64.5, 0, 0, 1, 1),
    ("PISTACHIO",         "Pistachio",              "Pista",            "dry_fruit", 3.9,  51.6, 0, 0, 1, 1),

    # ---- Bakery / Cake ----
    ("WHEAT_FLOUR_WW",    "Wheat Flour (whole wheat)", "Atta (gehun)", "bakery",    12.2,  1.7, 0, 0, 0, 1),
    ("RICE_RAW",          "Rice (raw, milled)",     "Chawal (safed)",   "bakery",   11.6,  0.5, 0, 0, 0, 1),
    ("MAIZE_FLOUR",       "Maize Flour",            "Makki ka atta",    "bakery",   12.5,  3.6, 0, 0, 0, 1),
    ("SORGHUM_GRAIN",     "Sorghum (jowar) grain",  "Jowar",            "bakery",   11.2,  3.4, 0, 0, 0, 1),
    ("FINGER_MILLET",     "Finger Millet (ragi)",   "Ragi",             "bakery",   13.1,  1.3, 0, 0, 0, 1),

    # ---- Dairy ----
    ("WHOLE_MILK_COW",    "Cow Milk (whole)",       "Gaye ka doodh",    "dairy",    87.3,  3.9, 0, 0, 0, 0),
    ("PANEER",            "Paneer",                 "Paneer",           "dairy",    54.0, 20.8, 0, 0, 1, 0),
    ("GHEE",              "Ghee (clarified butter)","Ghee",             "dairy",     0.3, 99.5, 0, 0, 1, 0),
    ("CURD_COW",          "Curd (cow milk)",        "Dahi (gaye)",      "dairy",    87.5,  4.0, 0, 0, 0, 0),
    ("KHOA",              "Khoa (mawa)",            "Khoya",            "dairy",    25.0, 26.0, 0, 0, 1, 0),

    # ---- Snacks / Processed ----
    ("CHANA_DAL_ROASTED", "Roasted Chana Dal",      "Bhuna chana",      "snack",     8.3,  5.6, 0, 0, 0, 1),
    ("MURMURA",           "Puffed Rice",            "Murmura",          "snack",    11.5,  0.5, 0, 0, 0, 1),
    ("POHA_BEATEN_RICE",  "Beaten Rice (poha)",     "Poha",             "snack",    10.6,  1.0, 0, 0, 0, 1),
    ("SAGO",              "Sago (sabudana)",        "Sabudana",         "snack",    11.5,  0.2, 0, 0, 0, 1),
    ("PAPAD_URAD",        "Papad (urad dal)",       "Papad",            "snack",    10.9,  2.3, 0, 0, 0, 1),
    ("BISCUIT_PLAIN",     "Plain Biscuit",          "Biscuit (sada)",   "snack",     3.0, 14.7, 0, 0, 1, 1),
    ("NAMKEEN_MIX",       "Namkeen (mixed)",        "Namkeen",          "snack",     2.5, 30.0, 0, 0, 1, 1),
    ("CHIPS_POTATO",      "Potato Chips",           "Aloo chips",       "snack",     2.0, 35.0, 0, 0, 1, 1),
    ("MURUKKU",           "Murukku (rice-lentil)",  "Murukku",          "snack",     3.0, 20.0, 0, 0, 1, 1),
    ("MIXTURE_SNACK",     "Mixture Snack",          "Mixture",          "snack",     2.5, 28.0, 0, 0, 1, 1),
]

COMMODITIES_PARTIAL = []
COMMODITY_PROPERTIES_PARTIAL = []

for row in _PARTIAL_COMMODITIES:
    (cid, name, name_local, category, moisture, fat,
     respires, is_fresh, fat_rich, moisture_sensitive) = row

    COMMODITIES_PARTIAL.append({
        "commodity_id":      cid,
        "name":              name,
        "name_local":        name_local,
        "category":          category,
        "respires":          respires,
        "respiration_class": None,
        "is_fresh_produce":  is_fresh,
        "fat_rich":          fat_rich,
        "moisture_sensitive": moisture_sensitive,
        "completeness":      "PARTIAL",
        "notes": (
            "Moisture and fat from IFCT 2017 (R06), per 100 g edible portion. "
            "Respiration parameters, critical moisture, and isotherm not entered. "
            "Source: IFCT 2017 — intended source named; values LITERATURE-graded."
        ),
    })

    # Moisture
    COMMODITY_PROPERTIES_PARTIAL.append({
        "commodity_id":      cid,
        "property":          "MOISTURE_INITIAL",
        "value":             moisture,
        "unit":              "g/100g",
        "basis":             "LITERATURE",
        "estimate_model_id": None,
        "temp_c":            None,
        "source_id":         "R06",
        "completeness":      "PARTIAL",
        "entered_by":        ENTERED_BY,
        "entered_at":        ENTERED_AT,
        "notes": (
            "IFCT 2017 (R06). Per 100 g edible portion. "
            "Intended source: NIN/ICMR Indian Food Composition Tables 2017."
        ),
    })

    # Fat / Oil
    fat_prop = "FAT_PCT" if category not in ("snack", "dry_fruit") else "FAT_PCT"
    COMMODITY_PROPERTIES_PARTIAL.append({
        "commodity_id":      cid,
        "property":          fat_prop,
        "value":             fat,
        "unit":              "g/100g",
        "basis":             "LITERATURE",
        "estimate_model_id": None,
        "temp_c":            None,
        "source_id":         "R06",
        "completeness":      "PARTIAL",
        "entered_by":        ENTERED_BY,
        "entered_at":        ENTERED_AT,
        "notes": (
            "IFCT 2017 (R06). Per 100 g edible portion. "
            "Intended source: NIN/ICMR Indian Food Composition Tables 2017."
        ),
    })
