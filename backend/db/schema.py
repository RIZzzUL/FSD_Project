"""
db/schema.py — DDL for SIH26236 database.

Mirrors DATA_MODEL.md exactly. Every table, column type, NOT NULL
constraint, and check constraint is taken verbatim from that document.
No physics, no endpoint logic here.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "sih26236.db"


CREATE_STATEMENTS: list[str] = [
    # -----------------------------------------------------------------
    # source
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS source (
        source_id       TEXT    PRIMARY KEY,
        citation        TEXT    NOT NULL,
        locator         TEXT,
        grade           TEXT    NOT NULL CHECK (grade IN ('A','B','C','D')),
        retrieved_at    TEXT,
        sha256          TEXT,
        archive_path    TEXT,
        access_status   TEXT    NOT NULL
                                CHECK (access_status IN (
                                    'ARCHIVED','LOCATED_NOT_ARCHIVED','NOT_OBTAINED')),
        limitations     TEXT    NOT NULL
    )
    """,

    # -----------------------------------------------------------------
    # materials (Core packaging materials table)
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS materials (
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        name                    TEXT    NOT NULL UNIQUE,
        common_name             TEXT    NOT NULL,
        example_products        TEXT    NOT NULL,
        otr_min                 REAL    NOT NULL,
        otr_max                 REAL    NOT NULL,
        otr_unit                TEXT    NOT NULL,
        wvtr_min                REAL    NOT NULL,
        wvtr_max                REAL    NOT NULL,
        wvtr_unit               TEXT    NOT NULL,
        thickness_min_microns   REAL    NOT NULL,
        thickness_max_microns   REAL    NOT NULL,
        cost_per_sqm_inr_approx REAL    NOT NULL,
        sustainability_tag      TEXT    NOT NULL,
        fat_resistance          TEXT    NOT NULL CHECK (fat_resistance IN ('good', 'poor')),
        confidence_grade        TEXT    NOT NULL CHECK (confidence_grade IN ('validated', 'indicative')),
        source_citation         TEXT    NOT NULL
    )
    """,

    # -----------------------------------------------------------------
    # material
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS material (
        material_id             TEXT    PRIMARY KEY,
        family                  TEXT    NOT NULL,
        display_name            TEXT    NOT NULL,
        contact_eligible        INTEGER NOT NULL CHECK (contact_eligible IN (0,1)),
        service_temp_min_c      REAL,
        service_temp_max_c      REAL,
        recyclability_class     TEXT,
        biodegradability_rating INTEGER CHECK (biodegradability_rating BETWEEN 1 AND 5),
        notes                   TEXT
    )
    """,

    # -----------------------------------------------------------------
    # material_property
    # DATA_MODEL.md §2: NOT NULL on temp_c / rh_pct / driving_force_basis
    # for transmission properties OTR, WVTR, CTR enforced by check constraint.
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS material_property (
        property_id         INTEGER PRIMARY KEY AUTOINCREMENT,
        material_id         TEXT    NOT NULL REFERENCES material(material_id),
        property            TEXT    NOT NULL
                                    CHECK (property IN (
                                        'OTR','WVTR','CTR',
                                        'THICKNESS_UM',
                                        'SEAL_TEMP_MIN_C','SEAL_TEMP_MAX_C',
                                        'TENSILE_YIELD_MD_MPA','TENSILE_YIELD_TD_MPA',
                                        'TENSILE_BREAK_MD_MPA','TENSILE_BREAK_TD_MPA',
                                        'ELONGATION_BREAK_MD_PCT','ELONGATION_BREAK_TD_PCT',
                                        'TEAR_MD','TEAR_TD',
                                        'HAZE_PCT','DART_IMPACT','COST_PER_KG'
                                    )),
        value               REAL    NOT NULL,
        unit                TEXT    NOT NULL,
        std_dev             REAL,
        replicates          INTEGER,
        temp_c              REAL,
        rh_pct              REAL,
        driving_force_basis TEXT,
        method              TEXT    NOT NULL,
        source_id           TEXT    NOT NULL REFERENCES source(source_id),
        grade               TEXT    NOT NULL CHECK (grade IN ('A','B','C','D')),
        completeness        TEXT    NOT NULL
                                    CHECK (completeness IN ('FULL','PARTIAL','CROSS_CHECK_ONLY')),
        entered_by          TEXT    NOT NULL,
        entered_at          TEXT    NOT NULL,
        notes               TEXT,
        CHECK (
            property NOT IN ('OTR','WVTR','CTR')
            OR (    temp_c              IS NOT NULL
                AND rh_pct             IS NOT NULL
                AND driving_force_basis IS NOT NULL)
        )
    )
    """,

    # -----------------------------------------------------------------
    # structure + material_layer (schema only; not seeded in this sprint)
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS structure (
        structure_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name                TEXT    NOT NULL,
        is_laminate         INTEGER NOT NULL CHECK (is_laminate IN (0,1)),
        perforated          INTEGER NOT NULL CHECK (perforated IN (0,1)),
        removed_area_m2     REAL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS material_layer (
        layer_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        structure_id    INTEGER NOT NULL REFERENCES structure(structure_id),
        position        INTEGER NOT NULL,
        material_id     TEXT    NOT NULL REFERENCES material(material_id),
        thickness_um    REAL    NOT NULL,
        role            TEXT    NOT NULL CHECK (role IN ('OUTER','BARRIER','SEAL','BULK'))
    )
    """,

    # -----------------------------------------------------------------
    # commodity
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS commodity (
        commodity_id        TEXT    PRIMARY KEY,
        name                TEXT    NOT NULL,
        name_local          TEXT,
        category            TEXT    NOT NULL,
        respires            INTEGER NOT NULL CHECK (respires IN (0,1)),
        respiration_class   TEXT    CHECK (respiration_class IN ('LOW','MEDIUM','HIGH','VERY_HIGH')),
        is_fresh_produce    INTEGER NOT NULL CHECK (is_fresh_produce IN (0,1)),
        fat_rich            INTEGER NOT NULL DEFAULT 0 CHECK (fat_rich IN (0,1)),
        moisture_sensitive  INTEGER NOT NULL DEFAULT 0 CHECK (moisture_sensitive IN (0,1)),
        completeness        TEXT    NOT NULL
                                    CHECK (completeness IN ('FULL','PARTIAL','CROSS_CHECK_ONLY')),
        notes               TEXT
    )
    """,

    # -----------------------------------------------------------------
    # commodity_property
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS commodity_property (
        cp_id           INTEGER PRIMARY KEY AUTOINCREMENT,
        commodity_id    TEXT    NOT NULL REFERENCES commodity(commodity_id),
        property        TEXT    NOT NULL
                                CHECK (property IN (
                                    'MOISTURE_INITIAL','MOISTURE_CRITICAL',
                                    'WATER_ACTIVITY_CRITICAL',
                                    'FAT_PCT','OIL_PCT','PH',
                                    'RESPIRATION_RATE_O2','RESPIRATION_RATE_CO2',
                                    'MICHAELIS_VM_O2','MICHAELIS_KM_O2','MICHAELIS_KI_O2',
                                    'MICHAELIS_VM_CO2','MICHAELIS_KM_CO2','MICHAELIS_KI_CO2',
                                    'ISOTHERM_SLOPE','O2_TOLERANCE_MG_PER_KG'
                                )),
        value           REAL    NOT NULL,
        unit            TEXT    NOT NULL,
        basis           TEXT    NOT NULL
                                CHECK (basis IN ('MEASURED','LITERATURE',
                                                 'USER_SUPPLIED','ESTIMATED')),
        estimate_model_id INTEGER,
        temp_c          REAL,
        source_id       TEXT    NOT NULL REFERENCES source(source_id),
        completeness    TEXT    NOT NULL
                                CHECK (completeness IN ('FULL','PARTIAL','CROSS_CHECK_ONLY')),
        entered_by      TEXT    NOT NULL,
        entered_at      TEXT    NOT NULL,
        notes           TEXT,
        CHECK (basis != 'ESTIMATED' OR estimate_model_id IS NOT NULL)
    )
    """,

    # -----------------------------------------------------------------
    # physical_parameter
    # -----------------------------------------------------------------
    """
    CREATE TABLE IF NOT EXISTS physical_parameter (
        parameter_id    TEXT    PRIMARY KEY,
        value           REAL    NOT NULL,
        unit            TEXT    NOT NULL,
        validity_min    REAL,
        validity_max    REAL,
        source_id       TEXT    NOT NULL REFERENCES source(source_id),
        notes           TEXT
    )
    """,
]

INDEX_STATEMENTS: list[str] = [
    "CREATE INDEX IF NOT EXISTS ix_materials_name ON materials(name)",
    "CREATE INDEX IF NOT EXISTS ix_mp_material  ON material_property(material_id)",
    "CREATE INDEX IF NOT EXISTS ix_mp_property  ON material_property(property)",
    "CREATE INDEX IF NOT EXISTS ix_cp_commodity ON commodity_property(commodity_id)",
    "CREATE INDEX IF NOT EXISTS ix_cp_property  ON commodity_property(property)",
]


def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Create all tables and indexes. Safe to call on an existing DB."""
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    for stmt in CREATE_STATEMENTS + INDEX_STATEMENTS:
        conn.execute(stmt)

    # Lightweight migration: ensure materials table has common_name and example_products
    table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='materials'"
    ).fetchone()
    if table_exists:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(materials)").fetchall()]
        if "common_name" not in cols:
            conn.execute("ALTER TABLE materials ADD COLUMN common_name TEXT")
        if "example_products" not in cols:
            conn.execute("ALTER TABLE materials ADD COLUMN example_products TEXT")

    conn.commit()
    return conn


if __name__ == "__main__":
    conn = init_db()
    print(f"Database initialised at {DB_PATH}")
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    print("Tables:", [t[0] for t in tables])
    conn.close()
