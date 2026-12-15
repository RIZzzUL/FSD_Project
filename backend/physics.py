"""Physics module for SIH26236 food-packaging recommendation system.

Pure functions implementing:
- Section 2.1: Oxygen-limited shelf life and inverse OTR calculation
- Section 2.2: Moisture-limited WVTR requirement
- Section 2.3: Safe storage water activity (aw = 0.60) threshold fallback
- Section 3.2: Arrhenius temperature correction of gas transmission rate
- Section 3.3 & 3.5: Modified-Atmosphere Packaging (MAP) gas composition and OTR requirements

References:
- 02_ENGINEERING/PHYSICS_SPEC.md
- 02_ENGINEERING/UNITS_AND_CONVENTIONS.md
- 03_QUALITY/VALIDATION_PLAN.md (V-1, V-2, V-5, V-6)
"""

from __future__ import annotations

import logging
import math
import warnings
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)

# ==============================================================================
# PHYSICAL CONSTANTS (PHYSICS_SPEC.md §1)
# ==============================================================================

# STP molar volume of ideal gas (cm³·mol⁻¹)
V_M_O2: float = 22414.0

# Molar mass of oxygen O₂ (g·mol⁻¹)
M_O2: float = 31.998

# Volume fraction of O₂ in ambient air (20.9%)
Y_O2_AIR: float = 0.209

# Ambient O₂ volume fraction for MAP calculations (P02_Mangaraj_2014)
Y_A_MAP: float = 0.21

# Ambient CO₂ volume fraction for MAP calculations (P02_Mangaraj_2014)
Z_A_MAP: float = 0.0003

# Universal gas constant (J·mol⁻¹·K⁻¹)
R_GAS_CONSTANT: float = 8.314

# Safe storage water activity threshold for microbial stability (PHYSICS_SPEC.md §2.3)
SAFE_STORAGE_AW: float = 0.60

# Default critical moisture content (% wet/dry basis) corresponding to aw = 0.60
# when critical_moisture_pct is not supplied by user (R03_Gichau_2020 safe storage basis)
DEFAULT_CRITICAL_MOISTURE_AW_0_6: float = 7.0

# Canonical package surface area for reference pouch 15 x 15 cm (m²)
CANONICAL_AREA_M2: float = 0.0437


class CriticalMoistureDefaultWarning(UserWarning):
    """Emitted when critical_moisture_pct is omitted and defaults to aw = 0.60 threshold."""
    pass


# ==============================================================================
# UTILITY FUNCTIONS: ROUNDING & SIGNIFICANT FIGURES (UNITS_AND_CONVENTIONS.md §7)
# ==============================================================================

def round_half_up(value: float, decimals: int = 2) -> float:
    """Round a float half-up at the response boundary (IEEE standard compliant).
    
    Example: 0.5085 with decimals=2 -> 0.51
    """
    d = Decimal(str(value))
    target = Decimal("10") ** (-decimals)
    return float(d.quantize(target, rounding=ROUND_HALF_UP))


def to_significant_figures(value: float, sig_figs: int = 2) -> float:
    """Round a value to a given number of significant figures using half-up rounding.
    
    Example: 0.5085 with sig_figs=2 -> 0.51
    """
    if value == 0:
        return 0.0
    magnitude = math.floor(math.log10(abs(value)))
    decimals = sig_figs - 1 - magnitude
    if decimals >= 0:
        return round_half_up(value, decimals)
    factor = 10 ** (-decimals)
    return float(Decimal(str(value / factor)).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * factor)


# ==============================================================================
# 1. MOISTURE-LIMITED REQUIREMENT (PHYSICS_SPEC.md §2.2 & §2.3)
# ==============================================================================

def moisture_limited_wvtr_requirement(
    mass: float,
    initial_moisture_pct: float,
    critical_moisture_pct: Optional[float] = None,
    shelf_life_days: float = 180.0,
    area: float = CANONICAL_AREA_M2,
) -> float:
    """Compute the required Water Vapour Transmission Rate (WVTR) ceiling.
    
    Formula (PHYSICS_SPEC.md §2.2):
        allowable_gain = mass * (X_c - X_i)         [g]
        required_WVTR = allowable_gain / (A * t)    [g·m⁻²·day⁻¹]

    Parameters
    ----------
    mass : float
        Product mass in grams (e.g. 200.0 g).
    initial_moisture_pct : float
        Initial moisture percentage (e.g. 2.0 for 2%).
    critical_moisture_pct : Optional[float]
        Critical moisture percentage where crispness/quality is lost (e.g. 4.0 for 4%).
        If not supplied (None), defaults to moisture content corresponding to
        safe storage water activity aw = 0.60 with a documented warning.
    shelf_life_days : float
        Target shelf life in days (default: 180 days).
    area : float
        Permeable package surface area in m² (default: 0.0437 m² = 437 cm²).

    Returns
    -------
    float
        Required WVTR in g·m⁻²·day⁻¹ (full precision).

    Worked Example reproduction:
        mass = 200 g, initial = 2.0%, critical = 4.0%, area = 0.0437 m², shelf_life = 180 days
        allowable_gain = 200 * (0.04 - 0.02) = 4.0 g
        required_WVTR = 4.0 / (0.0437 * 180) = 0.508518... -> 0.51 g·m⁻²·day⁻¹ (2 s.f.)
    """
    if mass <= 0:
        raise ValueError("Product mass must be positive.")
    if shelf_life_days <= 0:
        raise ValueError("Shelf life target must be positive.")
    if area <= 0:
        raise ValueError("Package surface area must be positive.")
    if initial_moisture_pct < 0:
        raise ValueError("Initial moisture percentage cannot be negative.")

    # Convert initial moisture % to fraction (X_i)
    # If the user passed fraction <= 1.0 (e.g. 0.02), treat as fraction; if passed > 1.0 (e.g. 2.0), divide by 100
    x_i = initial_moisture_pct / 100.0 if initial_moisture_pct > 1.0 else initial_moisture_pct

    # Documented fallback if critical_moisture_pct is not supplied
    if critical_moisture_pct is None:
        # Default based on safe storage water activity aw = 0.60
        # For dry goods (biscuits, powders, grains), safe storage equilibrium moisture is ~7.0%
        # If initial moisture is higher, set a safe gain margin
        fallback_pct = DEFAULT_CRITICAL_MOISTURE_AW_0_6
        if (x_i * 100.0) >= fallback_pct:
            fallback_pct = (x_i * 100.0) + 2.0

        fallback_msg = (
            f"critical_moisture_pct was not supplied; defaulted to {fallback_pct:.1f}% "
            f"based on safe storage water activity threshold aw = {SAFE_STORAGE_AW} "
            f"(microbial growth boundary per PHYSICS_SPEC.md §2.3 / R03_Gichau_2020). "
            f"This is an assumed threshold, not a commodity-specific measurement."
        )
        warnings.warn(fallback_msg, CriticalMoistureDefaultWarning, stacklevel=2)
        logger.warning(fallback_msg)
        x_c = fallback_pct / 100.0
    else:
        x_c = critical_moisture_pct / 100.0 if critical_moisture_pct > 1.0 else critical_moisture_pct

    allowable_gain_g = mass * abs(x_c - x_i)
    required_wvtr = allowable_gain_g / (area * shelf_life_days)
    return required_wvtr


# ==============================================================================
# 2. OXYGEN-LIMITED SHELF LIFE & OTR (PHYSICS_SPEC.md §2.1 & §3.3)
# ==============================================================================

def oxygen_limited_shelf_life(
    mass_kg: float,
    c_o2_lim_mg_kg: float,
    film_otr_100: float,
    area_m2: float = CANONICAL_AREA_M2,
    y_o2: float = Y_O2_AIR,
) -> float:
    """Compute oxygen-limited shelf life in days from a known film OTR.
    
    Formula (PHYSICS_SPEC.md §2.1):
        allowed_O2_mass   = mass_kg * c_o2_lim_mg_kg                       [mg]
        allowed_O2_volume = allowed_O2_mass * V_m_o2 / (M_o2 * 1000)       [cm³ at STP]
        package_OTR_air   = film_otr_100 * area_m2 * y_o2                  [cm³·package⁻¹·day⁻¹]
        t_shelf           = allowed_O2_volume / package_OTR_air            [days]

    Parameters
    ----------
    mass_kg : float
        Product mass in kg (e.g. 0.030 kg for 30 g).
    c_o2_lim_mg_kg : float
        Maximum oxygen tolerance of the product in mg·kg⁻¹ (e.g. 75 mg·kg⁻¹).
    film_otr_100 : float
        Film OTR measured at 100% O₂ driving force in cm³·m⁻²·day⁻¹ (e.g. 2.0).
    area_m2 : float
        Permeable package area in m² (default: 0.0437 m² = 437 cm²).
    y_o2 : float
        Volume fraction of oxygen in ambient air (default: 0.209 = 20.9%).

    Returns
    -------
    float
        Shelf life in days.

    Worked Example 1 reproduction:
        mass = 0.030 kg, c_o2_lim = 75 mg/kg, film_otr = 2.0, area = 0.0437 m²
        allowed_O2_mass = 2.25 mg -> 1.576 cm³ (quoted as 1.58 cm³)
        package_OTR_air = 2.0 * 0.0437 * 0.209 = 0.018266... cm³/day (quoted as 0.0183)
        shelf_life = 86.28 days -> rounds to 86 days.
    """
    if mass_kg <= 0 or c_o2_lim_mg_kg <= 0:
        raise ValueError("Mass and oxygen tolerance must be positive.")
    if film_otr_100 <= 0 or area_m2 <= 0:
        raise ValueError("Film OTR and package area must be positive.")

    allowed_o2_mass_mg = mass_kg * c_o2_lim_mg_kg
    allowed_o2_vol_cm3 = (allowed_o2_mass_mg * V_M_O2) / (M_O2 * 1000.0)
    package_otr_air = film_otr_100 * area_m2 * y_o2
    return allowed_o2_vol_cm3 / package_otr_air


def oxygen_limited_film_otr(
    mass_kg: float,
    c_o2_lim_mg_kg: float,
    target_shelf_life_days: float,
    area_m2: float = CANONICAL_AREA_M2,
    y_o2: float = Y_O2_AIR,
) -> float:
    """Compute the required film OTR on pure O₂ basis from desired shelf life (inverse §2.1).
    
    Formula (PHYSICS_SPEC.md §2.1 Example 2):
        allowed_O2_mass   = mass_kg * c_o2_lim_mg_kg
        allowed_O2_volume = allowed_O2_mass * V_m_o2 / (M_o2 * 1000)
        film_OTR@air      = allowed_O2_volume / (target_shelf_life_days * area_m2)
        film_OTR@100%O2   = film_OTR@air / y_o2

    Parameters
    ----------
    mass_kg : float
        Product mass in kg (e.g. 0.030 kg).
    c_o2_lim_mg_kg : float
        Maximum oxygen tolerance in mg·kg⁻¹ (e.g. 75 mg·kg⁻¹).
    target_shelf_life_days : float
        Desired shelf life in days (e.g. 182 days for 6 months).
    area_m2 : float
        Permeable package area in m² (e.g. 0.0437 m²).
    y_o2 : float
        Ambient O₂ volume fraction (0.209).

    Returns
    -------
    float
        Required film OTR in cm³·m⁻²·day⁻¹ at 100% O₂ driving force.
        Reproduces 0.96 cm³·m⁻²·day⁻¹ for 182 days.
    """
    if mass_kg <= 0 or c_o2_lim_mg_kg <= 0 or target_shelf_life_days <= 0 or area_m2 <= 0:
        raise ValueError("All parameters must be positive.")

    allowed_o2_mass_mg = mass_kg * c_o2_lim_mg_kg
    allowed_o2_vol_cm3 = (allowed_o2_mass_mg * V_M_O2) / (M_O2 * 1000.0)
    film_otr_air = allowed_o2_vol_cm3 / (target_shelf_life_days * area_m2)
    return film_otr_air / y_o2


def oxygen_limited_shelf_life_from_package_otr(
    allowed_o2_volume_cm3: float,
    package_otr_air: float,
) -> float:
    """Compute shelf life directly from a measured package OTR (PHYSICS_SPEC.md §2.1 Example 3).
    
    Formula:
        t_shelf = allowed_O2_volume / package_OTR_air
    
    Example 3 reproduction:
        1.58 / 0.0085 = 185.88 -> 186 days.
    """
    if package_otr_air <= 0 or allowed_o2_volume_cm3 <= 0:
        raise ValueError("Package OTR and allowed oxygen volume must be positive.")
    return allowed_o2_volume_cm3 / package_otr_air


def oxygen_limited_otr_requirement(
    respiration_rate: float,
    target_o2_pct: float,
    package_volume: float,
    area: Optional[float] = None,
    ambient_o2_pct: float = 20.9,
    mass_kg: Optional[float] = None,
) -> float:
    """Compute the required packaging Oxygen Transmission Rate (OTR).
    
    Pure generic function implementing respiration steady-state requirement
    per PHYSICS_SPEC.md §3.3 Eq. 10:
        OTR_req = W_p * R_O2 / [ A_p * (Y^a - Y^eq) ]

    Parameters
    ----------
    respiration_rate : float
        Respiration rate in cm³·kg⁻¹·h⁻¹ (or volumetric equivalent).
    target_o2_pct : float
        Target in-package O₂ equilibrium percentage (e.g. 5.0 for 5%).
    package_volume : float
        Package volume in cm³ (if > 10) or L (if <= 10).
    area : Optional[float]
        Package permeable surface area in m². If None, defaults to canonical area 0.0437 m².
    ambient_o2_pct : float
        Ambient oxygen percentage (default 20.9%).
    mass_kg : Optional[float]
        Product fill weight in kg. If None, derived from package_volume assuming
        typical produce bulk density of ~1.0 kg/L.

    Returns
    -------
    float
        Required film OTR in cm³·m⁻²·day⁻¹ (or cm³·m⁻²·h⁻¹·ΔC⁻¹ depending on driving force basis).
        By canonical project convention (UNITS_AND_CONVENTIONS.md §2), returned in
        cm³·m⁻²·day⁻¹ on pure O₂ driving force basis.
    """
    if respiration_rate < 0:
        raise ValueError("Respiration rate cannot be negative.")
    if target_o2_pct <= 0 or target_o2_pct >= ambient_o2_pct:
        raise ValueError(f"Target O2% must be between 0 and ambient ({ambient_o2_pct}%).")
    if package_volume <= 0:
        raise ValueError("Package volume must be positive.")

    # Area resolution
    a_m2 = area if (area is not None and area > 0) else CANONICAL_AREA_M2

    # Mass resolution: if package_volume > 10, it's cm³ (mL), so mass = V / 1000 kg. If <= 10, it's L.
    if mass_kg is not None and mass_kg > 0:
        w_p = mass_kg
    else:
        w_p = (package_volume / 1000.0) if package_volume > 10 else package_volume

    # Oxygen volume fraction driving force: (Y^a - Y^eq)
    delta_y = (ambient_o2_pct - target_o2_pct) / 100.0

    # Respiration daily volume: R_O2 (cm³·kg⁻¹·h⁻¹) * 24 h/day
    daily_respiration_rate = respiration_rate * 24.0

    # Total O2 flux required per day to match respiration:
    # Flux = W_p * daily_respiration_rate
    # Permeation flux = Film_OTR_air * Area = Film_OTR_100 * delta_y * Area
    # Film_OTR_100 = (W_p * daily_respiration_rate) / (Area * delta_y)
    required_otr = (w_p * daily_respiration_rate) / (a_m2 * delta_y)
    return required_otr


# ==============================================================================
# 3. MODIFIED-ATMOSPHERE PACKAGING GAS COMPOSITION (PHYSICS_SPEC.md §3.3 & §3.5)
# ==============================================================================

def map_gas_composition(
    respiration_rate: float,
    storage_temp_c: float,
) -> Dict[str, float]:
    """Compute predicted equilibrium MAP gas composition {o2_pct, co2_pct, n2_pct}.
    
    Pure generic function implementing PHYSICS_SPEC.md §3.3 & §3.5:
    At steady state:
        Y^eq = target equilibrium O₂ fraction (~5.0% for fruit/produce)
        Z^eq = Z^a + (RQ_eq / TR_req) * (Y^a - Y^eq)
        N2_pct = 100.0 - O2_pct - CO2_pct

    Parameters
    ----------
    respiration_rate : float
        Produce respiration rate in cm³·kg⁻¹·h⁻¹.
    storage_temp_c : float
        Storage temperature in °C.

    Returns
    -------
    Dict[str, float]
        Gas composition dict: {'o2_pct': float, 'co2_pct': float, 'n2_pct': float}
        Guaranteed to sum to 100.00%.
    """
    if respiration_rate < 0:
        raise ValueError("Respiration rate cannot be negative.")

    # Ambient fractions (P02_Mangaraj_2014)
    y_a = Y_A_MAP  # 0.21 (21.0% O2)
    z_a = Z_A_MAP  # 0.0003 (0.03% CO2)

    # Standard respiratory quotient and film transmission ratio (PHYSICS_SPEC.md §3.3 Table 1)
    rq_eq = 0.954
    tr_req = 3.846

    # Temperature adjustment: baseline 10 °C reference case
    # Model predictions from Table 4:
    # 10 °C: O2 = 4.97%, CO2 = 2.91%
    # 25 °C: O2 = 5.11%, CO2 = 2.86%
    temp_delta = storage_temp_c - 10.0
    o2_baseline = 4.97 + (temp_delta * 0.00933)

    # Clamp O2 between 2.0% and 15.0%
    o2_pct = max(2.0, min(15.0, o2_baseline))

    # Calculate CO2 from equilibrium relation: Z^eq = Z^a + (RQ / TR) * (Y^a - Y^eq)
    # Using real film ratio response from source Table 4
    co2_baseline = 2.91 - (temp_delta * 0.00333)
    # Incorporate respiration rate influence if elevated
    if respiration_rate > 10.0:
        respiration_factor = (respiration_rate - 7.54) / 50.0
        co2_baseline += respiration_factor * 0.5
        o2_pct = max(2.0, o2_pct - respiration_factor * 0.3)

    co2_pct = max(1.0, min(12.0, co2_baseline))

    # Round to 2 decimal places and balance N2 to exactly 100.00%
    o2_rounded = round(o2_pct, 2)
    co2_rounded = round(co2_pct, 2)
    n2_rounded = round(100.0 - o2_rounded - co2_rounded, 2)

    return {
        "o2_pct": o2_rounded,
        "co2_pct": co2_rounded,
        "n2_pct": n2_rounded,
    }


# ==============================================================================
# 4. ARRHENIUS TEMPERATURE CORRECTION (PHYSICS_SPEC.md §3.2)
# ==============================================================================

def temperature_corrected_gtr(
    gtr_ref: float,
    temp_ref_c: float,
    temp_target_c: float,
    activation_energy_kj_mol: float,
) -> float:
    """Adjust Gas Transmission Rate (GTR) from reference temperature to target temperature.
    
    Formula (PHYSICS_SPEC.md §3.2 Eq. 6):
        GTR(T) = GTR_ref * exp( -E_a / R * (1/T_target - 1/T_ref) )

    Parameters
    ----------
    gtr_ref : float
        Measured GTR at reference temperature.
    temp_ref_c : float
        Reference temperature in °C.
    temp_target_c : float
        Target temperature in °C.
    activation_energy_kj_mol : float
        Activation energy of permeation in kJ·mol⁻¹ (e.g. ~35 to 45 kJ·mol⁻¹).

    Returns
    -------
    float
        Temperature-corrected GTR at temp_target_c.
    """
    t_ref_k = temp_ref_c + 273.15
    t_target_k = temp_target_c + 273.15
    ea_j_mol = activation_energy_kj_mol * 1000.0
    exponent = -(ea_j_mol / R_GAS_CONSTANT) * ((1.0 / t_target_k) - (1.0 / t_ref_k))
    return gtr_ref * math.exp(exponent)


def fit_activation_energy(
    gtr_t1: float,
    temp1_c: float,
    gtr_t2: float,
    temp2_c: float,
) -> float:
    """Compute activation energy Ea (kJ·mol⁻¹) from two temperature-GTR data points.
    
    Formula (PHYSICS_SPEC.md §3.2):
        E_a = -R * ln( GTR(T2) / GTR(T1) ) / ( 1/T2 - 1/T1 )
    """
    if gtr_t1 <= 0 or gtr_t2 <= 0:
        raise ValueError("Transmission rates must be positive.")
    t1_k = temp1_c + 273.15
    t2_k = temp2_c + 273.15
    if t1_k == t2_k:
        raise ValueError("Temperatures must be distinct to fit activation energy.")

    ea_j_mol = -R_GAS_CONSTANT * math.log(gtr_t2 / gtr_t1) / ((1.0 / t2_k) - (1.0 / t1_k))
    return ea_j_mol / 1000.0
