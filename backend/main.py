"""
main.py — FastAPI application for SIH26236 Food-Packaging Material Recommendation System.

Provides the /recommend API endpoint taking user-supplied food properties directly:
- commodity_name, moisture_pct, critical_moisture_pct, fat_oil_pct, ph,
  respiration_rate, desired_shelf_life_days, storage_temp_c, relative_humidity_pct,
  storage_type, transport_duration_hrs.

Pipeline:
1. Validates inputs and handles refusal cases without guessing (R-02 / R-04).
2. Calls physics.py for moisture-limited WVTR, oxygen-limited OTR, and MAP gas composition.
3. Filters materials from SQLite database against barrier and fat-resistance constraints.
4. Explains each eliminated material with exact failure mode and margin (e.g. "3.2x too permeable").
5. Ranks surviving candidates by weighted score (barrier efficiency, cost, sustainability).
6. Returns top recommendation + 2 alternatives with technical specs, common names, example products,
   and plain-language reasoning.
"""

from __future__ import annotations

import logging
import math
import sqlite3
import warnings
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from physics import (
        CANONICAL_AREA_M2,
        DEFAULT_CRITICAL_MOISTURE_AW_0_6,
        SAFE_STORAGE_AW,
        CriticalMoistureDefaultWarning,
        map_gas_composition,
        moisture_limited_wvtr_requirement,
        oxygen_limited_film_otr,
        oxygen_limited_otr_requirement,
        round_half_up,
        to_significant_figures,
    )
    from db.schema import DB_PATH, init_db
    from seed.seed_materials import seed_materials
except ImportError:
    from backend.physics import (
        CANONICAL_AREA_M2,
        DEFAULT_CRITICAL_MOISTURE_AW_0_6,
        SAFE_STORAGE_AW,
        CriticalMoistureDefaultWarning,
        map_gas_composition,
        moisture_limited_wvtr_requirement,
        oxygen_limited_film_otr,
        oxygen_limited_otr_requirement,
        round_half_up,
        to_significant_figures,
    )
    from backend.db.schema import DB_PATH, init_db
    from backend.seed.seed_materials import seed_materials

logger = logging.getLogger(__name__)

import os
import shutil
from contextlib import asynccontextmanager

import tempfile

def get_effective_db_path() -> Path:
    """Finds or creates a writable SQLite DB in the system temp directory."""
    tmp_db = Path(tempfile.gettempdir()) / "sih26236.db"
    if tmp_db.exists() and tmp_db.stat().st_size > 0:
        return tmp_db

    # Look for candidate existing db files in the bundle
    candidates = [
        DB_PATH,
        Path(__file__).parent / "sih26236.db",
        Path.cwd() / "sih26236.db",
        Path.cwd() / "backend" / "sih26236.db",
    ]
    for c in candidates:
        try:
            if c.exists() and c.is_file() and c.stat().st_size > 0:
                shutil.copy2(c, tmp_db)
                return tmp_db
        except Exception:
            pass

    # If no candidate DB file exists, create and seed directly
    try:
        conn = init_db(tmp_db)
        seed_materials(conn)
        conn.close()
    except Exception as e:
        logger.error("Failed to self-seed database: %s", e)

    return tmp_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise SQLite database and ensure materials table exists and is seeded."""
    try:
        target_path = get_effective_db_path()
        conn = init_db(target_path)
        seed_materials(conn)
        conn.close()
    except Exception as e:
        logger.warning("DB init/seed skipped or read-only: %s", e)
    yield

app = FastAPI(
    title="SIH26236 Food Packaging Material Recommendation System",
    version="0.3.0",
    description="Physics-based food-packaging material recommendation engine and materials database.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db_connection() -> sqlite3.Connection:
    """Helper to acquire a connection to the SQLite database, self-healing if needed."""
    target_path = get_effective_db_path()
    conn = sqlite3.connect(str(target_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        table_exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='materials'"
        ).fetchone()
        if not table_exists:
            init_db(target_path)
            seed_materials(conn)
    except Exception as e:
        logger.error("Auto-recovery seed failed: %s", e)

    return conn


# -----------------------------------------------------------------------------
# Pydantic Schemas
# -----------------------------------------------------------------------------

class RecommendRequest(BaseModel):
    commodity_name: Optional[str] = Field("Generic Commodity", description="Name or category of the food product")
    moisture_pct: Optional[float] = Field(None, description="Initial food moisture content percentage")
    critical_moisture_pct: Optional[float] = Field(None, description="Critical moisture percentage where quality is lost")
    fat_oil_pct: Optional[float] = Field(0.0, description="Fat or oil content percentage")
    ph: Optional[float] = Field(6.5, description="Food pH")
    respiration_rate: Optional[float] = Field(0.0, description="Produce respiration rate in cm³·kg⁻¹·h⁻¹")
    desired_shelf_life_days: Optional[float] = Field(None, description="Target shelf life in days")
    storage_temp_c: Optional[float] = Field(25.0, description="Storage temperature in °C")
    relative_humidity_pct: Optional[float] = Field(65.0, description="Storage relative humidity %")
    storage_type: Optional[str] = Field("ambient", description="'ambient', 'chilled', or 'frozen'")
    transport_duration_hrs: Optional[float] = Field(24.0, description="Transport duration in hours")
    package_mass_g: Optional[float] = Field(200.0, description="Package product mass in grams")
    package_area_m2: Optional[float] = Field(CANONICAL_AREA_M2, description="Permeable film area in m²")
    package_volume_cm3: Optional[float] = Field(618.0, description="Package volume in cm³")


class MaterialItem(BaseModel):
    id: int
    name: str
    common_name: str
    example_products: str
    otr_range: str
    wvtr_range: str
    thickness_range_microns: str
    cost_per_sqm_inr_approx: float
    sustainability_tag: str
    fat_resistance: str
    confidence_grade: str
    source_citation: str
    rank: int
    match_score: float
    estimated_shelf_life_days: float
    reasoning: str


class EliminatedItem(BaseModel):
    id: int
    name: str
    common_name: str
    failed_constraint: str
    required_value: str
    actual_value: str
    margin: str
    reason: str


class RefusalMissingItem(BaseModel):
    parameter: str
    why_needed: str
    how_to_supply: str
    would_unblock: List[str]


class RefusalPayload(BaseModel):
    missing: List[RefusalMissingItem]
    reason: str
    next_best_action: str
    partial_results: Optional[Dict[str, Any]] = None
    nearest_candidate: Optional[Dict[str, Any]] = None


class RequirementSummary(BaseModel):
    binding_constraint: str
    wvtr_required: Dict[str, Any]
    otr_required: Dict[str, Any]
    map_gas_composition: Optional[Dict[str, float]] = None
    conditions: Dict[str, Any]
    derivation_notes: List[str]


class RecommendResponse(BaseModel):
    status: str
    commodity: str
    requirement: Optional[RequirementSummary] = None
    recommendation: Optional[MaterialItem] = None
    alternatives: List[MaterialItem] = Field(default_factory=list)
    eliminated_materials: List[EliminatedItem] = Field(default_factory=list)
    total_evaluated: int = 10
    total_survived: int = 0
    summary_reasoning: str
    refusal: Optional[RefusalPayload] = None
    warnings: List[str] = Field(default_factory=list)


# -----------------------------------------------------------------------------
# Recommendation Engine Core Logic
# -----------------------------------------------------------------------------

def evaluate_recommendation_logic(inputs: Dict[str, Any]) -> RecommendResponse:
    """
    Core algorithm:
    1. Validates inputs; refuses if essential input missing with no safe default.
    2. Calls physics.py for WVTR, OTR, and MAP gas composition.
    3. Evaluates DB materials against WVTR ceiling, OTR ceiling/band, and fat resistance.
    4. Explains eliminated materials with failure margin.
    5. Scores and ranks survivors (barrier efficiency, cost, sustainability).
    6. Assembles response with top pick + 2 alternatives.
    """
    commodity_name = str(inputs.get("commodity_name") or inputs.get("commodity") or "Food Product")
    moisture = inputs.get("moisture_pct")
    if moisture is None:
        moisture = inputs.get("initial_moisture_pct")
    critical_moisture = inputs.get("critical_moisture_pct")
    if critical_moisture is None:
        critical_moisture = inputs.get("moisture_critical")
    
    fat_oil = float(inputs.get("fat_oil_pct") or inputs.get("fat_pct") or inputs.get("fat_oil_content_pct") or 0.0)
    ph = float(inputs.get("ph") or 6.5)
    respiration = float(inputs.get("respiration_rate") or 0.0)
    shelf_life = inputs.get("desired_shelf_life_days")
    if shelf_life is None:
        shelf_life = inputs.get("shelf_life_days") or inputs.get("shelf_life")
    
    temp_c = float(inputs.get("storage_temp_c") or inputs.get("storage_temp") or inputs.get("temp_c") or 25.0)
    rh_pct = float(inputs.get("relative_humidity_pct") or inputs.get("rh_pct") or 65.0)
    storage_type = str(inputs.get("storage_type") or "ambient").lower().strip()
    transport_hrs = float(inputs.get("transport_duration_hrs") or inputs.get("transport_duration") or 24.0)
    mass_g = float(inputs.get("package_mass_g") or inputs.get("mass") or 200.0)
    area_m2 = float(inputs.get("package_area_m2") or inputs.get("area") or CANONICAL_AREA_M2)
    vol_cm3 = float(inputs.get("package_volume_cm3") or inputs.get("package_volume") or 618.0)

    emitted_warnings: List[str] = []

    # -------------------------------------------------------------------------
    # 1. Refusal Check: Missing inputs without safe default (R-02)
    # -------------------------------------------------------------------------
    missing_items: List[RefusalMissingItem] = []

    if moisture is None:
        missing_items.append(
            RefusalMissingItem(
                parameter="moisture_pct",
                why_needed="Initial food moisture content is essential to determine moisture ingress/loss driving force and compute required WVTR.",
                how_to_supply="Specify initial moisture percentage (e.g., 2.0% for biscuits, 12% for flour, 85% for fresh produce).",
                would_unblock=["HC-01_WVTR_CEILING", "moisture_limited_wvtr_requirement"],
            )
        )

    if shelf_life is None or float(shelf_life) <= 0:
        missing_items.append(
            RefusalMissingItem(
                parameter="desired_shelf_life_days",
                why_needed="Shelf life target defines the permissible transmission flux over time.",
                how_to_supply="Provide desired storage duration in days (e.g. 90, 180, 365).",
                would_unblock=["HC-01_WVTR_CEILING", "HC-03_OTR_CEILING"],
            )
        )

    # For high-moisture commodities (> 20% moisture, e.g. fresh produce, dairy, bakery):
    # A dry-food aw=0.6 threshold cannot be safely defaulted because it represents 7% moisture,
    # which would imply catastrophic 70%+ dehydration before failure!
    if moisture is not None and float(moisture) > 20.0 and critical_moisture is None:
        missing_items.append(
            RefusalMissingItem(
                parameter="critical_moisture_pct",
                why_needed=(
                    f"For high-moisture commodity '{commodity_name}' ({float(moisture)}% moisture), "
                    f"safe dry-storage water activity aw=0.60 default cannot be safely substituted. "
                    f"Critical moisture limit is required to prevent desiccation/wilting without guessing."
                ),
                how_to_supply=(
                    "Provide critical_moisture_pct representing acceptable lower moisture limit "
                    "(e.g. 80.0% for an 85% moisture produce item, representing ~5% allowable weight loss)."
                ),
                would_unblock=["HC-02_WVTR_FLOOR", "accurate moisture-loss calculation"],
            )
        )

    if missing_items:
        return RecommendResponse(
            status="R-02_MISSING_PRODUCT_PARAMETER",
            commodity=commodity_name,
            total_evaluated=0,
            total_survived=0,
            summary_reasoning=(
                f"Recommendation refused for '{commodity_name}' because required product parameter(s) "
                f"are missing with no valid safe default: {', '.join([m.parameter for m in missing_items])}. "
                f"Per SIH26236 evidence policy, the system refuses to guess rather than inventing an ungrounded specification."
            ),
            refusal=RefusalPayload(
                missing=missing_items,
                reason="Required product parameter(s) absent with no scientifically valid default.",
                next_best_action=(
                    f"Supply {missing_items[0].parameter} to enable reliable physics calculation."
                ),
                partial_results={
                    "respiration_computable": respiration > 0,
                    "fat_filter_applicable": fat_oil > 15.0,
                },
            ),
            warnings=emitted_warnings,
        )

    moisture_val = float(moisture)
    shelf_life_val = float(shelf_life)
    critical_moisture_val = float(critical_moisture) if critical_moisture is not None else None

    # -------------------------------------------------------------------------
    # 2. Physics Computations
    # -------------------------------------------------------------------------
    # Moisture-limited WVTR requirement
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        wvtr_req = moisture_limited_wvtr_requirement(
            mass=mass_g,
            initial_moisture_pct=moisture_val,
            critical_moisture_pct=critical_moisture_val,
            shelf_life_days=shelf_life_val,
            area=area_m2,
        )
        for w in captured:
            emitted_warnings.append(str(w.message))

    wvtr_rounded = round_half_up(wvtr_req, 2)

    # Oxygen / MAP Requirement
    map_gas = None
    derivation_notes = [
        f"WVTR ceiling computed via mass balance (PHYSICS_SPEC.md §2.2): mass={mass_g}g, "
        f"initial_moisture={moisture_val}%, shelf_life={shelf_life_val}d, area={area_m2}m² -> {wvtr_rounded} g/(m²·day)"
    ]

    if respiration > 0:
        binding_constraint = "RESPIRATION_EQUILIBRIUM"
        otr_req = oxygen_limited_otr_requirement(
            respiration_rate=respiration,
            target_o2_pct=5.0,
            package_volume=vol_cm3,
            area=area_m2,
            mass_kg=mass_g / 1000.0,
        )
        map_gas = map_gas_composition(respiration_rate=respiration, storage_temp_c=temp_c)
        derivation_notes.append(
            f"OTR requirement derived from steady-state Michaelis-Menten respiration ({respiration} cm³/kg·h) "
            f"at target 5.0% O2 equilibrium (PHYSICS_SPEC.md §3.3 Eq. 10)."
        )
        derivation_notes.append(
            f"Equilibrium MAP gas composition calculated: O2={map_gas['o2_pct']}%, "
            f"CO2={map_gas['co2_pct']}%, N2={map_gas['n2_pct']}%."
        )
    else:
        if fat_oil >= 15.0:
            binding_constraint = "OXIDATION_AND_FAT_MIGRATION"
            derivation_notes.append(
                f"Elevated lipid content ({fat_oil}% fat/oil > 15% threshold): "
                f"oxidative rancidity and grease permeation govern packaging failure mode."
            )
        else:
            binding_constraint = "MOISTURE_GAIN"
            derivation_notes.append(
                f"Dry/crisp product format: moisture gain and crispness loss govern packaging failure mode."
            )

        otr_req = oxygen_limited_film_otr(
            mass_kg=mass_g / 1000.0,
            c_o2_lim_mg_kg=75.0,
            target_shelf_life_days=shelf_life_val,
            area_m2=area_m2,
        )
        derivation_notes.append(
            f"OTR ceiling derived from oxygen uptake limit (75 mg/kg O2 tolerance over {shelf_life_val} days per PHYSICS_SPEC.md §2.1)."
        )

    otr_rounded = round_half_up(otr_req, 2)

    requirement_summary = RequirementSummary(
        binding_constraint=binding_constraint,
        wvtr_required={"value": wvtr_rounded, "unit": "g/(m2.day)", "direction": "ceiling"},
        otr_required={"value": otr_rounded, "unit": "cm3/(m2.day)", "direction": "ceiling"},
        map_gas_composition=map_gas,
        conditions={
            "storage_temp_c": temp_c,
            "relative_humidity_pct": rh_pct,
            "storage_type": storage_type,
            "transport_duration_hrs": transport_hrs,
        },
        derivation_notes=derivation_notes,
    )

    # -------------------------------------------------------------------------
    # 3. Query Database & Constraint Filtering
    # -------------------------------------------------------------------------
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, common_name, example_products,
               otr_min, otr_max, otr_unit,
               wvtr_min, wvtr_max, wvtr_unit,
               thickness_min_microns, thickness_max_microns,
               cost_per_sqm_inr_approx, sustainability_tag,
               fat_resistance, confidence_grade, source_citation
        FROM materials
        ORDER BY id
    """)
    rows = cursor.fetchall()
    conn.close()

    survivors: List[Dict[str, Any]] = []
    eliminations: List[EliminatedItem] = []

    for r in rows:
        row = dict(r)
        name = row["name"]
        common_name = row["common_name"]
        mat_id = row["id"]

        # Filter A: Fat/Oil Resistance Filter (User requirement: fat > 15% eliminates fat_resistance = 'poor')
        if fat_oil > 15.0 and row["fat_resistance"] == "poor":
            eliminations.append(
                EliminatedItem(
                    id=mat_id,
                    name=name,
                    common_name=common_name,
                    failed_constraint="HC-11_FAT_RESISTANCE",
                    required_value="fat_resistance = 'good'",
                    actual_value=f"fat_resistance = '{row['fat_resistance']}'",
                    margin="Non-resistant to lipids",
                    reason=(
                        f"Fat/grease resistance is poor for high-fat product ({fat_oil}% fat/oil > 15% threshold) — "
                        f"causes oil swelling, grease staining, and barrier delamination."
                    ),
                )
            )
            continue

        # Filter B: Frozen embrittlement check
        if (storage_type == "frozen" or temp_c < 0) and "BOPP" in name:
            eliminations.append(
                EliminatedItem(
                    id=mat_id,
                    name=name,
                    common_name=common_name,
                    failed_constraint="HC-09_STORAGE_BAND_COMPATIBILITY",
                    required_value="Ductile service range down to sub-zero temperatures",
                    actual_value="BOPP glass transition Tg ≈ 0°C",
                    margin="Cold embrittlement",
                    reason=(
                        f"BOPP film undergoes glass transition embrittlement below 0°C (Tg ≈ 0°C) — "
                        f"brittle failure and cracking risk under sub-zero storage ({temp_c}°C)."
                    ),
                )
            )
            continue

        # Filter C: Moisture barrier (WVTR ceiling)
        # If the film's best (lowest) WVTR is greater than required WVTR ceiling, it cannot protect the food
        if row["wvtr_min"] > wvtr_req:
            margin_ratio = row["wvtr_min"] / wvtr_req
            eliminations.append(
                EliminatedItem(
                    id=mat_id,
                    name=name,
                    common_name=common_name,
                    failed_constraint="HC-01_WVTR_CEILING",
                    required_value=f"≤ {wvtr_rounded} g/(m2.day)",
                    actual_value=f"{row['wvtr_min']}–{row['wvtr_max']} {row['wvtr_unit']}",
                    margin=f"{margin_ratio:.1f}x too permeable",
                    reason=(
                        f"WVTR too high: film minimum transmission ({row['wvtr_min']} g/m²/day) exceeds "
                        f"required ceiling ({wvtr_rounded} g/m²/day) by {margin_ratio:.1f}x — cannot prevent "
                        f"moisture absorption and texture degradation."
                    ),
                )
            )
            continue

        # Filter D: Gas barrier for respiring produce (Suffocation / Anaerobic risk)
        if respiration > 5.0 and row["otr_max"] < 10.0:
            eliminations.append(
                EliminatedItem(
                    id=mat_id,
                    name=name,
                    common_name=common_name,
                    failed_constraint="HC-04_OTR_RESPIRATION_BAND",
                    required_value="Sufficient OTR to avoid produce suffocation",
                    actual_value=f"{row['otr_min']}–{row['otr_max']} {row['otr_unit']}",
                    margin="Barrier too hermetic (suffocation risk)",
                    reason=(
                        f"OTR too low: hermetic barrier ({row['otr_max']} cm³/m²/day) starves active produce "
                        f"respiration ({respiration} cm³/kg·h) — causes anaerobic fermentation and ethanol spoilage unless micro-perforated."
                    ),
                )
            )
            continue

        # Filter E: High Oxygen Sensitivity OTR ceiling (for non-respiring high lipid/vitamin foods)
        if respiration == 0 and (fat_oil > 15.0 or shelf_life_val >= 180):
            # If film's lowest OTR exceeds requirement by more than 2.0x
            if row["otr_min"] > (otr_req * 2.0) and row["otr_min"] > 100.0:
                margin_ratio = row["otr_min"] / otr_req
                eliminations.append(
                    EliminatedItem(
                        id=mat_id,
                        name=name,
                        common_name=common_name,
                        failed_constraint="HC-03_OTR_CEILING",
                        required_value=f"≤ {otr_rounded} cm3/(m2.day)",
                        actual_value=f"{row['otr_min']}–{row['otr_max']} {row['otr_unit']}",
                        margin=f"{margin_ratio:.1f}x too permeable to oxygen",
                        reason=(
                            f"OTR too high: film oxygen transmission ({row['otr_min']} cm³/m²/day) exceeds "
                            f"computed ceiling ({otr_rounded} cm³/m²/day) by {margin_ratio:.1f}x — "
                            f"cannot prevent oxidative rancidity over {shelf_life_val} days."
                        ),
                    )
                )
                continue

        # Candidate passed all hard constraints!
        survivors.append(row)

    # -------------------------------------------------------------------------
    # 4. Refusal Check: No Material Meets Requirements (R-04)
    # -------------------------------------------------------------------------
    if not survivors:
        nearest = None
        if eliminations:
            # Sort eliminations by permeability margin if numeric
            nearest = {
                "name": eliminations[0].name,
                "common_name": eliminations[0].common_name,
                "failed_constraint": eliminations[0].failed_constraint,
                "margin": eliminations[0].margin,
                "reason": eliminations[0].reason,
            }

        return RecommendResponse(
            status="R-04_NO_CANDIDATE_MEETS_REQUIREMENT",
            commodity=commodity_name,
            requirement=requirement_summary,
            total_evaluated=len(rows),
            total_survived=0,
            eliminated_materials=eliminations,
            summary_reasoning=(
                f"None of the {len(rows)} packaging materials in the database meet the strict barrier requirements "
                f"(WVTR ≤ {wvtr_rounded} g/m²/day, OTR ≤ {otr_rounded} cm³/m²/day) for '{commodity_name}'. "
                f"All held candidate materials were eliminated by physical constraints."
            ),
            refusal=RefusalPayload(
                missing=[],
                reason=f"No held packaging material satisfies the computed barrier ceiling of {wvtr_rounded} g/(m²·day).",
                nearest_candidate=nearest,
                next_best_action=(
                    "Consider high-barrier vacuum pouches, multi-layer aluminum foil laminates with PVDC barrier coating, "
                    "lowering storage temperature to decrease permeation driving force, or reducing shelf life target."
                ),
            ),
            warnings=emitted_warnings,
        )

    # -------------------------------------------------------------------------
    # 5. Ranking Surviving Materials
    # -------------------------------------------------------------------------
    # Ranking formula:
    # 1. Barrier margin efficiency (40%): reward films that meet WVTR comfortably without extreme over-engineering
    # 2. Cost score (35%): lower cost is better
    # 3. Sustainability score (25%): biodegradable > recyclable mono-material > multi-layer
    ranked_candidates: List[MaterialItem] = []

    for cand in survivors:
        # Barrier efficiency
        wvtr_min = cand["wvtr_min"]
        safety_margin = wvtr_req / max(1e-4, wvtr_min)
        if 1.0 <= safety_margin <= 4.0:
            barrier_score = 1.0  # optimal fit
        elif safety_margin < 1.0:
            barrier_score = 0.5
        else:
            # Over-engineering penalty
            barrier_score = max(0.4, 1.0 - 0.08 * math.log(safety_margin))

        # Cost score (INR range 5.0 to 35.0)
        cost = cand["cost_per_sqm_inr_approx"]
        cost_score = max(0.1, min(1.0, (35.0 - cost) / 30.0))

        # Sustainability score
        tag = cand["sustainability_tag"]
        if "Biodegradable" in tag or "Compostable" in tag:
            sust_score = 1.0
        elif "mono-material" in tag or "Recyclable (Code" in tag:
            sust_score = 0.85
        elif "Recyclable with caveats" in tag:
            sust_score = 0.65
        else:
            sust_score = 0.30

        total_score = round(100.0 * (0.40 * barrier_score + 0.35 * cost_score + 0.25 * sust_score), 1)

        # Plain language reasoning for this candidate
        cand_reasoning = (
            f"Meets the required WVTR ceiling of {wvtr_rounded} g/(m²·day) with a {safety_margin:.1f}x safety factor. "
            f"Offers cost efficiency at ₹{cost:.1f}/m² and aligns with sustainability standards ({tag})."
        )

        item = MaterialItem(
            id=cand["id"],
            name=cand["name"],
            common_name=cand["common_name"],
            example_products=cand["example_products"],
            otr_range=f"{cand['otr_min']}–{cand['otr_max']} {cand['otr_unit']}",
            wvtr_range=f"{cand['wvtr_min']}–{cand['wvtr_max']} {cand['wvtr_unit']}",
            thickness_range_microns=f"{cand['thickness_min_microns']}–{cand['thickness_max_microns']} µm",
            cost_per_sqm_inr_approx=cost,
            sustainability_tag=tag,
            fat_resistance=cand["fat_resistance"],
            confidence_grade=cand["confidence_grade"],
            source_citation=cand["source_citation"],
            rank=0,
            match_score=total_score,
            estimated_shelf_life_days=shelf_life_val,
            reasoning=cand_reasoning,
        )
        ranked_candidates.append(item)

    # Sort descending by match score
    ranked_candidates.sort(key=lambda x: x.match_score, reverse=True)
    for idx, cand in enumerate(ranked_candidates, start=1):
        cand.rank = idx

    top_recommendation = ranked_candidates[0]
    alternatives = ranked_candidates[1:3]

    # Global summary reasoning
    summary_reasoning = (
        f"For '{commodity_name}' with {moisture_val}% initial moisture and {shelf_life_val}-day shelf life, "
        f"physics mass-balance establishes a required WVTR ceiling of {wvtr_rounded} g/(m²·day) and OTR of {otr_rounded} cm³/(m²·day). "
        f"{top_recommendation.name} ({top_recommendation.common_name}) is the top recommendation (Score: {top_recommendation.match_score}/100) "
        f"due to its optimal barrier fit, economical cost of ₹{top_recommendation.cost_per_sqm_inr_approx}/m², and {top_recommendation.sustainability_tag}. "
        f"{len(eliminations)} alternative candidate(s) were eliminated due to insufficient moisture barrier or inadequate grease resistance."
    )

    return RecommendResponse(
        status="R-01_OK",
        commodity=commodity_name,
        requirement=requirement_summary,
        recommendation=top_recommendation,
        alternatives=alternatives,
        eliminated_materials=eliminations,
        total_evaluated=len(rows),
        total_survived=len(survivors),
        summary_reasoning=summary_reasoning,
        refusal=None,
        warnings=emitted_warnings,
    )


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------

@app.get("/", tags=["infra"])
def root():
    """Root endpoint for status and documentation links."""
    return {
        "status": "online",
        "service": "SIH26236 Food Packaging Recommendation Engine",
        "version": "0.3.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["infra"])
def health():
    """Liveness check and materials database verification."""
    try:
        conn = get_db_connection()
        count = conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
        conn.close()
        return {"status": "ok", "materials_count": count}
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.get("/debug", tags=["infra"])
def debug():
    """Diagnostic check for serverless environments."""
    try:
        target = get_effective_db_path()
        conn = get_db_connection()
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        count = conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0] if "materials" in tables else 0
        conn.close()
        return {
            "status": "ok",
            "effective_db_path": str(target),
            "db_exists": target.exists(),
            "tables": tables,
            "materials_count": count,
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.get("/api/v1/materials", tags=["materials"])
@app.get("/materials", tags=["materials"])
def get_materials():
    """Returns all 10 materials with common_name, example_products, and technical barrier specs."""
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT id, name, common_name, example_products,
               otr_min, otr_max, otr_unit,
               wvtr_min, wvtr_max, wvtr_unit,
               thickness_min_microns, thickness_max_microns,
               cost_per_sqm_inr_approx, sustainability_tag,
               fat_resistance, confidence_grade, source_citation
        FROM materials
        ORDER BY id
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/recommend", response_model=RecommendResponse, tags=["recommendation"])
@app.post("/api/v1/recommend", response_model=RecommendResponse, tags=["recommendation"])
async def recommend(request: Request):
    """
    Receives food properties (moisture%, fat/oil%, pH, respiration rate, shelf life,
    storage temp, RH, storage type, transport duration).
    
    Accepts both flat JSON payloads and nested API_CONTRACT.md format.
    Returns computed requirements, top recommendation + 2 alternatives,
    and detailed elimination rationale.
    """
    body: Dict[str, Any] = {}
    try:
        raw_body = await request.json()
        if isinstance(raw_body, dict):
            body = raw_body
    except Exception:
        body = {}

    extracted: Dict[str, Any] = {}

    # Support nested API contract format if supplied
    if "commodity" in body and isinstance(body["commodity"], dict):
        com = body["commodity"]
        extracted["commodity_name"] = com.get("id") or com.get("name")
        overrides = com.get("or_overrides", {})
        if "moisture_initial" in overrides:
            extracted["moisture_pct"] = overrides["moisture_initial"].get("value")
        if "moisture_critical" in overrides:
            extracted["critical_moisture_pct"] = overrides["moisture_critical"].get("value")
        if "fat_pct" in overrides:
            extracted["fat_oil_pct"] = overrides["fat_pct"].get("value")
        if "ph" in overrides:
            extracted["ph"] = overrides["ph"].get("value")

    if "requirement" in body and isinstance(body["requirement"], dict):
        req = body["requirement"]
        if "shelf_life" in req and isinstance(req["shelf_life"], dict):
            extracted["desired_shelf_life_days"] = req["shelf_life"].get("value")
        elif "shelf_life" in req:
            extracted["desired_shelf_life_days"] = req["shelf_life"]
        
        if "storage_temperature" in req and isinstance(req["storage_temperature"], dict):
            extracted["storage_temp_c"] = req["storage_temperature"].get("value")
        elif "storage_temperature" in req:
            extracted["storage_temp_c"] = req["storage_temperature"]
            
        if "relative_humidity" in req and isinstance(req["relative_humidity"], dict):
            extracted["relative_humidity_pct"] = req["relative_humidity"].get("value")
        elif "relative_humidity" in req:
            extracted["relative_humidity_pct"] = req["relative_humidity"]

        if "storage_type" in req:
            extracted["storage_type"] = req["storage_type"]
        if "transport_conditions" in req or "transport_duration_hrs" in req:
            extracted["transport_duration_hrs"] = req.get("transport_duration_hrs") or 24.0

    if "package" in body and isinstance(body["package"], dict):
        pkg = body["package"]
        if "fill_weight" in pkg and isinstance(pkg["fill_weight"], dict):
            val = pkg["fill_weight"].get("value", 0.20)
            extracted["package_mass_g"] = val * 1000.0 if val <= 10.0 else val
        if "permeable_area" in pkg and isinstance(pkg["permeable_area"], dict):
            extracted["package_area_m2"] = pkg["permeable_area"].get("value")
        if "free_volume" in pkg and isinstance(pkg["free_volume"], dict):
            extracted["package_volume_cm3"] = pkg["free_volume"].get("value")

    # Merge flat keys
    for k, v in body.items():
        if k not in ("commodity", "requirement", "package", "preferences", "options") and v is not None:
            extracted[k] = v

    return evaluate_recommendation_logic(extracted)


@app.get("/recommend", response_model=RecommendResponse, tags=["recommendation"])
def recommend_get(
    commodity_name: Optional[str] = "Generic Food",
    moisture_pct: Optional[float] = 2.0,
    critical_moisture_pct: Optional[float] = 4.0,
    fat_oil_pct: Optional[float] = 5.0,
    ph: Optional[float] = 6.5,
    respiration_rate: Optional[float] = 0.0,
    desired_shelf_life_days: Optional[float] = 180.0,
    storage_temp_c: Optional[float] = 25.0,
    relative_humidity_pct: Optional[float] = 65.0,
    storage_type: Optional[str] = "ambient",
    transport_duration_hrs: Optional[float] = 24.0,
):
    """GET endpoint for easy query-parameter testing of recommendations."""
    return evaluate_recommendation_logic({
        "commodity_name": commodity_name,
        "moisture_pct": moisture_pct,
        "critical_moisture_pct": critical_moisture_pct,
        "fat_oil_pct": fat_oil_pct,
        "ph": ph,
        "respiration_rate": respiration_rate,
        "desired_shelf_life_days": desired_shelf_life_days,
        "storage_temp_c": storage_temp_c,
        "relative_humidity_pct": relative_humidity_pct,
        "storage_type": storage_type,
        "transport_duration_hrs": transport_duration_hrs,
    })
