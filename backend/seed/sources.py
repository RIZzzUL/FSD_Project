"""
seed/sources.py — Seed the source table from SOURCE_LIBRARY.md / MANIFEST.json.

Only the sources actually referenced by seeded rows are inserted here.
"""

SOURCES = [
    {
        "source_id": "P02",
        "citation": (
            "Mangaraj S, Goswami TK, Giri SK, Joshy CG (2014). "
            "Design and development of modified atmosphere packaging system for "
            "guava (cv. Baruipur). J Food Sci Technol 51(11):2925-2946."
        ),
        "locator": "Table 3 (film properties); Eqs 3-14, 19 (MAP); Table 4 (validation)",
        "grade": "A",
        "retrieved_at": None,
        "sha256": None,
        "archive_path": "05_REFERENCES/papers/P02_Mangaraj_2014.pdf",
        "access_status": "ARCHIVED",
        "limitations": (
            "Properties for BOPP, PVC, LDPE only; guava cv. Baruipur only; "
            "no humidity dependence of OTR; temperatures 10-25 C only."
        ),
    },
    {
        "source_id": "R03",
        "citation": (
            "Gichau AW, Okoth JK, Makokha AO (2020). "
            "Moisture sorption isotherm and shelf life prediction of complementary "
            "food based on amaranth-sorghum grains. "
            "J Food Sci Technol 57(3):962-970. doi:10.1007/s13197-019-04129-2. "
            "PMC7026356."
        ),
        "locator": "Table 1 (isotherm models); §3.1 (critical moisture); §4.1 (Heiss-Eichner)",
        "grade": "A",
        "retrieved_at": "2026-09-01",
        "sha256": None,
        "archive_path": None,
        "access_status": "LOCATED_NOT_ARCHIVED",
        "limitations": (
            "Single product only (amaranth-sorghum, 90:10, steeped and germinated). "
            "Cannot establish values for any other commodity."
        ),
    },
    {
        "source_id": "R06",
        "citation": (
            "National Institute of Nutrition (ICMR), Hyderabad (2017). "
            "Indian Food Composition Tables 2017 (IFCT 2017). 585 pp."
        ),
        "locator": "Composition tables — moisture and fat columns for 528 key foods",
        "grade": "A",
        "retrieved_at": "2026-09-01",
        "sha256": None,
        "archive_path": "05_REFERENCES/papers/R06_IFCT2017.pdf",
        "access_status": "ARCHIVED",
        "limitations": (
            "Composition per 100 g edible portion, not as-packaged. "
            "pH not tabulated. Variety-level differences exist. "
            "Sorption isotherm and critical moisture not covered."
        ),
    },
]
