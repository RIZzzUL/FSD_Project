"""
seed/run_seed.py — Populate the SIH26236 database.

Run from the backend/ directory:
    python -m seed.run_seed

Creates the database if absent, then inserts all sources, materials,
material_properties, and commodity rows in the correct FK order.
Idempotent: existing rows are replaced (INSERT OR REPLACE).
"""

import sys
from pathlib import Path

# Allow running as a module from the backend/ root
sys.path.insert(0, str(Path(__file__).parent.parent))

import sqlite3
from db.schema import init_db, DB_PATH
from seed.sources import SOURCES
from seed.materials import MATERIALS, MATERIAL_PROPERTIES
from seed.commodities import (
    COMMODITIES_FULL, COMMODITY_PROPERTIES_FULL,
    COMMODITIES_PARTIAL, COMMODITY_PROPERTIES_PARTIAL,
)
from seed.seed_materials import seed_materials


def _insert(conn: sqlite3.Connection, table: str, rows: list[dict]) -> int:
    if not rows:
        return 0
    cols  = list(rows[0].keys())
    ph    = ", ".join("?" for _ in cols)
    col_s = ", ".join(cols)
    sql   = f"INSERT OR REPLACE INTO {table} ({col_s}) VALUES ({ph})"
    vals  = [tuple(r[c] for c in cols) for r in rows]
    conn.executemany(sql, vals)
    return len(rows)


def run(db_path: Path = DB_PATH) -> None:
    conn = init_db(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    n_mat_core = seed_materials(conn)
    n_src  = _insert(conn, "source",              SOURCES)
    n_mat  = _insert(conn, "material",             MATERIALS)
    n_mp   = _insert(conn, "material_property",    MATERIAL_PROPERTIES)

    all_commodities = COMMODITIES_FULL + COMMODITIES_PARTIAL
    all_cp          = COMMODITY_PROPERTIES_FULL + COMMODITY_PROPERTIES_PARTIAL

    n_com  = _insert(conn, "commodity",            all_commodities)
    n_cp   = _insert(conn, "commodity_property",   all_cp)

    conn.commit()

    # ----- Row-count summary -----
    def count(sql):
        return conn.execute(sql).fetchone()[0]

    print("=" * 60)
    print("SIH26236 seed complete")
    print("=" * 60)
    print(f"  core packaging materials   : {n_mat_core}")
    print(f"  sources inserted           : {n_src}")
    print(f"  materials inserted         : {n_mat}")
    print(f"  material_property rows     : {n_mp}")
    print()
    print(f"  commodities total          : {n_com}")
    sql_full    = "SELECT COUNT(*) FROM commodity WHERE completeness='FULL'"
    sql_partial = "SELECT COUNT(*) FROM commodity WHERE completeness='PARTIAL'"
    print(f"    full (validated)         : {count(sql_full)}")
    print(f"    partial (IFCT 2017 only) : {count(sql_partial)}")
    print(f"  commodity_property rows    : {n_cp}")
    print()

    # Material breakdown
    print("  Material property breakdown:")
    for mat in ("BOPP", "PVC", "LDPE"):
        n = count(f"SELECT COUNT(*) FROM material_property WHERE material_id='{mat}'")
        print(f"    {mat}: {n} rows")

    # Transmission-property check — verify all have conditions
    bad = conn.execute(
        "SELECT COUNT(*) FROM material_property "
        "WHERE property IN ('OTR','WVTR','CTR') "
        "AND (temp_c IS NULL OR rh_pct IS NULL OR driving_force_basis IS NULL)"
    ).fetchone()[0]
    print()
    if bad == 0:
        print("  CHECK: all transmission rows have temp_c / rh_pct / driving_force_basis — PASS")
    else:
        print(f"  CHECK: {bad} transmission rows MISSING conditions — FAIL")

    # Source_id NOT NULL check across both property tables
    bad_mp = count("SELECT COUNT(*) FROM material_property WHERE source_id IS NULL")
    bad_cp = count("SELECT COUNT(*) FROM commodity_property WHERE source_id IS NULL")
    if bad_mp == 0 and bad_cp == 0:
        print("  CHECK: all property rows have source_id — PASS")
    else:
        print(f"  CHECK: {bad_mp} material_property + {bad_cp} commodity_property missing source_id — FAIL")

    conn.close()


if __name__ == "__main__":
    run()
