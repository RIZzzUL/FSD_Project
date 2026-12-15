"""
seed/materials.py — Material rows: BOPP, PVC, LDPE.

All property values are taken verbatim from FILM_PROPERTIES.md §1,
which transcribes P02_Mangaraj_2014 Table 3.  Nothing is rounded or
estimated.  Units are the canonical units from UNITS_AND_CONVENTIONS.md.

Conditions notation
-------------------
WVTR: 38 C / 90 % RH, ASTM E96, driving_force_basis = '90PCT_RH'
OTR:  10 C / 90 % RH or 25 C / 70 % RH, ASTM D3985, basis = 'PER_DELTA_C'
CTR:  same as OTR, same method
THICKNESS: method = 'ASTM D374' (source prints 'ASTM D37' — preserved in notes)
"""

MATERIALS = [
    {
        "material_id": "BOPP",
        "family": "BOPP",
        "display_name": "Biaxially Oriented Polypropylene",
        "contact_eligible": 1,
        "service_temp_min_c": None,
        "service_temp_max_c": None,
        "recyclability_class": None,
        "biodegradability_rating": None,
        "notes": None,
    },
    {
        "material_id": "PVC",
        "family": "PVC",
        "display_name": "Polyvinyl Chloride",
        "contact_eligible": 1,
        "service_temp_min_c": None,
        "service_temp_max_c": None,
        "recyclability_class": None,
        "biodegradability_rating": None,
        "notes": None,
    },
    {
        "material_id": "LDPE",
        "family": "LDPE",
        "display_name": "Low-Density Polyethylene",
        "contact_eligible": 1,
        "service_temp_min_c": None,
        "service_temp_max_c": None,
        "recyclability_class": None,
        "biodegradability_rating": None,
        "notes": None,
    },
]

# Timestamp used for all seeded rows (ISO-8601)
ENTERED_AT = "2026-09-26T22:00:00+05:30"
ENTERED_BY = "seed_v1"
SOURCE_ID  = "P02"
GRADE      = "A"
COMPLETENESS = "FULL"

# Three replicates reported by P02 Table 3
REPLICATES = 3


def _mp(material_id, prop, value, unit, method,
        std_dev=None, temp_c=None, rh_pct=None, driving_force_basis=None,
        notes=None, completeness=COMPLETENESS):
    return {
        "material_id":         material_id,
        "property":            prop,
        "value":               value,
        "unit":                unit,
        "std_dev":             std_dev,
        "replicates":          REPLICATES if std_dev is not None else None,
        "temp_c":              temp_c,
        "rh_pct":              rh_pct,
        "driving_force_basis": driving_force_basis,
        "method":              method,
        "source_id":           SOURCE_ID,
        "grade":               GRADE,
        "completeness":        completeness,
        "entered_by":          ENTERED_BY,
        "entered_at":          ENTERED_AT,
        "notes":               notes,
    }


MATERIAL_PROPERTIES = [
    # ==============================================================
    # BOPP
    # ==============================================================

    # Identification
    _mp("BOPP", "THICKNESS_UM", 45.0, "um", "ASTM D374",
        notes="Source prints 'ASTM D37' — transcribed verbatim; likely D374"),

    # Mechanical — FILM_PROPERTIES.md §1 Mechanical table
    _mp("BOPP", "TENSILE_YIELD_MD_MPA",     14.3, "MPa", "ASTM D882"),
    _mp("BOPP", "TENSILE_YIELD_TD_MPA",     16.4, "MPa", "ASTM D882"),
    _mp("BOPP", "TENSILE_BREAK_MD_MPA",     14.9, "MPa", "ASTM D882"),
    _mp("BOPP", "TENSILE_BREAK_TD_MPA",     16.3, "MPa", "ASTM D882"),
    _mp("BOPP", "ELONGATION_BREAK_MD_PCT", 177.0, "%",   "ASTM D882"),
    _mp("BOPP", "ELONGATION_BREAK_TD_PCT", 428.0, "%",   "ASTM D882"),
    _mp("BOPP", "TEAR_MD", 0.81, "g/um", "ASTM D1922"),
    _mp("BOPP", "TEAR_TD", 3.79, "g/um", "ASTM D1922"),
    _mp("BOPP", "DART_IMPACT", 0.78, "g/um", "ASTM D2457",
        std_dev=0.03),

    # Optical & sealing
    _mp("BOPP", "HAZE_PCT", 1.35, "%", "ASTM D1003", std_dev=0.09),
    _mp("BOPP", "SEAL_TEMP_MIN_C", 180.0, "degC", "ASTM F88",
        notes="Source labels this ASTM F88 (a seal-strength method); "
              "values are seal temperatures — method attribution preserved verbatim per FILM_PROPERTIES.md §1"),
    _mp("BOPP", "SEAL_TEMP_MAX_C", 200.0, "degC", "ASTM F88",
        notes="Same method-label discrepancy as SEAL_TEMP_MIN_C"),

    # Barrier — WVTR
    _mp("BOPP", "WVTR", 4.91, "g/(m2.day)", "ASTM E96",
        std_dev=0.13, temp_c=38.0, rh_pct=90.0,
        driving_force_basis="90PCT_RH"),

    # Barrier — OTR (two conditions)
    _mp("BOPP", "OTR", 25.7, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=0.47, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("BOPP", "OTR", 79.1, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=6.5, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),

    # Barrier — CTR (two conditions)
    _mp("BOPP", "CTR", 87.2, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=6.2, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("BOPP", "CTR", 368.7, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=10.6, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),

    # ==============================================================
    # PVC
    # ==============================================================

    _mp("PVC", "THICKNESS_UM", 25.0, "um", "ASTM D374",
        notes="Source prints 'ASTM D37' — transcribed verbatim; likely D374"),

    _mp("PVC", "TENSILE_YIELD_MD_MPA",     52.0, "MPa", "ASTM D882"),
    _mp("PVC", "TENSILE_YIELD_TD_MPA",     58.0, "MPa", "ASTM D882"),
    _mp("PVC", "TENSILE_BREAK_MD_MPA",     52.0, "MPa", "ASTM D882"),
    _mp("PVC", "TENSILE_BREAK_TD_MPA",     53.0, "MPa", "ASTM D882"),
    _mp("PVC", "ELONGATION_BREAK_MD_PCT", 307.0, "%",   "ASTM D882"),
    _mp("PVC", "ELONGATION_BREAK_TD_PCT", 486.0, "%",   "ASTM D882"),
    _mp("PVC", "TEAR_MD", 0.47, "g/um", "ASTM D1922"),
    _mp("PVC", "TEAR_TD", 0.60, "g/um", "ASTM D1922"),
    _mp("PVC", "DART_IMPACT", 0.76, "g/um", "ASTM D2457",
        std_dev=0.05),

    _mp("PVC", "HAZE_PCT", 1.38, "%", "ASTM D1003", std_dev=0.06),
    _mp("PVC", "SEAL_TEMP_MIN_C", 125.0, "degC", "ASTM F88",
        notes="Source labels ASTM F88 (seal-strength method); values are temperatures"),
    _mp("PVC", "SEAL_TEMP_MAX_C", 180.0, "degC", "ASTM F88",
        notes="Same method-label discrepancy as SEAL_TEMP_MIN_C"),

    _mp("PVC", "WVTR", 34.8, "g/(m2.day)", "ASTM E96",
        std_dev=0.34, temp_c=38.0, rh_pct=90.0,
        driving_force_basis="90PCT_RH"),

    _mp("PVC", "OTR", 650.9, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=22.3, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("PVC", "OTR", 1894.3, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=41.9, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),

    _mp("PVC", "CTR", 3968.8, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=53.8, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("PVC", "CTR", 11992.6, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=65.8, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),

    # ==============================================================
    # LDPE
    # ==============================================================

    _mp("LDPE", "THICKNESS_UM", 40.0, "um", "ASTM D374",
        notes="Source prints 'ASTM D37' — transcribed verbatim; likely D374"),

    _mp("LDPE", "TENSILE_YIELD_MD_MPA",    9.2, "MPa", "ASTM D882"),
    _mp("LDPE", "TENSILE_YIELD_TD_MPA",    9.9, "MPa", "ASTM D882"),
    _mp("LDPE", "TENSILE_BREAK_MD_MPA",   18.5, "MPa", "ASTM D882"),
    _mp("LDPE", "TENSILE_BREAK_TD_MPA",   20.1, "MPa", "ASTM D882"),
    _mp("LDPE", "ELONGATION_BREAK_MD_PCT", 593.0, "%",  "ASTM D882"),
    _mp("LDPE", "ELONGATION_BREAK_TD_PCT", 817.0, "%",  "ASTM D882"),
    _mp("LDPE", "TEAR_MD",  1.93, "g/um", "ASTM D1922"),
    _mp("LDPE", "TEAR_TD", 18.6, "g/um",  "ASTM D1922"),
    _mp("LDPE", "DART_IMPACT", 2.6, "g/um", "ASTM D2457",
        std_dev=0.12),

    _mp("LDPE", "HAZE_PCT", 23.57, "%", "ASTM D1003", std_dev=0.31),
    _mp("LDPE", "SEAL_TEMP_MIN_C", 142.0, "degC", "ASTM F88",
        notes="Source labels ASTM F88 (seal-strength method); values are temperatures"),
    _mp("LDPE", "SEAL_TEMP_MAX_C", 180.0, "degC", "ASTM F88",
        notes="Same method-label discrepancy as SEAL_TEMP_MIN_C"),

    _mp("LDPE", "WVTR", 11.67, "g/(m2.day)", "ASTM E96",
        std_dev=0.23, temp_c=38.0, rh_pct=90.0,
        driving_force_basis="90PCT_RH"),

    _mp("LDPE", "OTR", 164.7, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=10.7, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("LDPE", "OTR", 502.7, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=18.7, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),

    _mp("LDPE", "CTR", 912.3, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=22.5, temp_c=10.0, rh_pct=90.0,
        driving_force_basis="PER_DELTA_C"),
    _mp("LDPE", "CTR", 2930.9, "cm3/(m2.h.deltaC)", "ASTM D3985",
        std_dev=29.6, temp_c=25.0, rh_pct=70.0,
        driving_force_basis="PER_DELTA_C"),
]
