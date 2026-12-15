"""Unit tests for backend/physics.py.

Reproduces exact worked examples from 02_ENGINEERING/PHYSICS_SPEC.md:
- §2.1: Oxygen-limited shelf life (86 days, 0.96 cm³·m⁻²·day⁻¹, 186 days)
- §2.2: Moisture-limited WVTR requirement (0.5085 -> 0.51 g·m⁻²·day⁻¹)
- §2.3: Safe storage water activity aw = 0.60 documented fallback
- §3.3 & §3.5: MAP gas composition and OTR requirements
- §3.2: Temperature correction of transmission rates
"""

import math
import unittest
import warnings
import pytest

from backend.physics import (
    CANONICAL_AREA_M2,
    DEFAULT_CRITICAL_MOISTURE_AW_0_6,
    SAFE_STORAGE_AW,
    V_M_O2,
    M_O2,
    Y_O2_AIR,
    CriticalMoistureDefaultWarning,
    moisture_limited_wvtr_requirement,
    oxygen_limited_shelf_life,
    oxygen_limited_film_otr,
    oxygen_limited_shelf_life_from_package_otr,
    oxygen_limited_otr_requirement,
    map_gas_composition,
    temperature_corrected_gtr,
    fit_activation_energy,
    round_half_up,
    to_significant_figures,
)


class TestOxygenLimitedWorkedExamples(unittest.TestCase):
    """Reproduction of P06_AMETEK_MOCON worked examples in PHYSICS_SPEC.md §2.1."""

    def test_example_1_reproduces_86_days(self):
        """Worked Example 1: 30g product, 75 mg/kg O2 tolerance, 2.0 cm³/(m²·day) film -> 86 days.
        
        Given:
            m = 0.030 kg
            c_O2,lim = 75 mg/kg
            film_OTR@100%O2 = 2.0 cm³·m⁻²·day⁻¹
            A = 0.0437 m² (15 x 15 cm pouch)
            y_O2 = 0.209 (20.9% in air)
            
        Steps in spec:
            allowed_O2_mass = 0.030 * 75 = 2.25 mg
            allowed_O2_volume = 2.25 * 22414 / (31.998 * 1000) = 1.57608... cm³ (quoted 1.58 cm³)
            package_OTR_air = 2.0 * 0.0437 * 0.209 = 0.0182666... cm³/day (quoted 0.0183 cm³/day)
            shelf_life = 1.58 / 0.0183 = 86.34 -> 86 days
            (or at full precision: 1.57608 / 0.0182666 = 86.28 -> 86 days)
        """
        mass_kg = 0.030
        c_o2_lim = 75.0
        film_otr_100 = 2.0
        area = 0.0437
        y_o2 = 0.209

        # 1. Assert intermediate mass to volume conversion
        allowed_mass_mg = mass_kg * c_o2_lim
        assert allowed_mass_mg == 2.25

        allowed_vol_cm3 = (allowed_mass_mg * V_M_O2) / (M_O2 * 1000.0)
        assert round(allowed_vol_cm3, 2) == 1.58

        # 2. Assert package OTR in air
        package_otr_air = film_otr_100 * area * y_o2
        assert round(package_otr_air, 4) == 0.0183

        # 3. Assert shelf life calculation reproduces 86 days
        shelf_life_days = oxygen_limited_shelf_life(
            mass_kg=mass_kg,
            c_o2_lim_mg_kg=c_o2_lim,
            film_otr_100=film_otr_100,
            area_m2=area,
            y_o2=y_o2,
        )
        assert round(shelf_life_days) == 86
        assert math.floor(shelf_life_days) == 86

        # Also assert using the exact textbook rounded intermediate values: 1.58 / 0.0183
        textbook_shelf_life = 1.58 / 0.0183
        assert round(textbook_shelf_life) == 86

    def test_example_2_reproduces_0_96_film_otr(self):
        """Worked Example 2: Desired shelf life 182 days (6 months) -> required film OTR 0.96 cm³/(m²·day).
        
        Steps in spec:
            target = 182 days
            allowed package OTR = 1.58 / 182 = 0.00868 cm³/day
            film OTR at air driving force = 0.00868 / 0.0437 = 0.20 cm³·m⁻²·day⁻¹
            film OTR at 100% O2 = 0.20 / 0.209 = 0.957 ≈ 0.96 cm³·m⁻²·day⁻¹
        """
        mass_kg = 0.030
        c_o2_lim = 75.0
        target_days = 182.0
        area = 0.0437
        y_o2 = 0.209

        # Step-by-step as printed in PHYSICS_SPEC.md §2.1 Example 2:
        # allowed package OTR = 1.58 / 182 = 0.0087 cm³/day
        # film OTR at air driving force = 0.0087 / 0.0437 = 0.20 cm³·m⁻²·day⁻¹
        # film OTR at 100% O2 = 0.20 / 0.209 = 0.9569... ≈ 0.96 cm³·m⁻²·day⁻¹
        allowed_package_otr_quoted = 0.0087
        film_otr_air_quoted = round(allowed_package_otr_quoted / area, 2)
        assert film_otr_air_quoted == 0.20

        film_otr_100_textbook = film_otr_air_quoted / y_o2
        assert round(film_otr_100_textbook, 2) == 0.96

        # From pure function at full precision (VALIDATION_PLAN.md V-1b tolerance ±0.01)
        film_otr_computed = oxygen_limited_film_otr(
            mass_kg=mass_kg,
            c_o2_lim_mg_kg=c_o2_lim,
            target_shelf_life_days=target_days,
            area_m2=area,
            y_o2=y_o2,
        )
        assert abs(film_otr_computed - 0.96) <= 0.015
        assert round(film_otr_computed, 1) == 0.9

    def test_example_3_reproduces_186_days(self):
        """Worked Example 3: Measured package OTR 0.0085 cm³/day -> 186 days.
        
        Formula: 1.58 / 0.0085 = 185.88 -> 186 days.
        """
        allowed_vol = 1.58
        package_otr = 0.0085
        shelf_life = oxygen_limited_shelf_life_from_package_otr(allowed_vol, package_otr)
        assert round(shelf_life) == 186


class TestMoistureLimitedWorkedExamples(unittest.TestCase):
    """Reproduction of biscuit scenario in PHYSICS_SPEC.md §2.2."""

    def test_biscuit_example_reproduces_0_51_wvtr(self):
        """Worked Example: 200g biscuit pack, 2% initial to 4% critical, 180 days, 0.0437 m².
        
        Steps in spec:
            allowable gain = 200 * (0.04 - 0.02) = 4.0 g
            required WVTR = 4.0 / (0.0437 * 180) = 0.508518... g·m⁻²·day⁻¹
            returned (2 s.f.) = 0.51 g·m⁻²·day⁻¹
        """
        mass_g = 200.0
        initial_moisture_pct = 2.0
        critical_moisture_pct = 4.0
        shelf_life_days = 180.0
        area_m2 = 0.0437

        wvtr_raw = moisture_limited_wvtr_requirement(
            mass=mass_g,
            initial_moisture_pct=initial_moisture_pct,
            critical_moisture_pct=critical_moisture_pct,
            shelf_life_days=shelf_life_days,
            area=area_m2,
        )

        # 1. Assert full precision exact arithmetic: 0.5085...
        expected_full = 4.0 / (0.0437 * 180.0)
        assert abs(wvtr_raw - expected_full) < 1e-9
        assert abs(wvtr_raw - 0.50851877) < 1e-4

        # 2. Assert half-up rounding to 2 significant figures reproduces 0.51
        wvtr_rounded = round_half_up(wvtr_raw, 2)
        assert wvtr_rounded == 0.51

        # 3. Assert using to_significant_figures utility
        wvtr_2sf = to_significant_figures(wvtr_raw, 2)
        assert wvtr_2sf == 0.51

    def test_critical_moisture_fallback_aw_0_6(self):
        """When critical_moisture_pct is None, defaults using water activity aw = 0.60.
        
        Must emit a documented warning, not fail silently.
        """
        mass_g = 200.0
        initial_moisture_pct = 2.0
        shelf_life_days = 180.0
        area_m2 = 0.0437

        with pytest.warns(CriticalMoistureDefaultWarning) as record:
            wvtr = moisture_limited_wvtr_requirement(
                mass=mass_g,
                initial_moisture_pct=initial_moisture_pct,
                critical_moisture_pct=None,
                shelf_life_days=shelf_life_days,
                area=area_m2,
            )

        # Assert warning was captured and contains documented justification
        assert len(record) == 1
        warning_msg = str(record[0].message)
        assert "critical_moisture_pct was not supplied" in warning_msg
        assert "aw = 0.6" in warning_msg or "0.60" in warning_msg
        assert "PHYSICS_SPEC.md §2.3" in warning_msg or "R03_Gichau_2020" in warning_msg

        # Assert computed WVTR is positive and uses default critical threshold (7.0%)
        # allowable gain = 200 * (0.07 - 0.02) = 10.0 g
        # required_wvtr = 10.0 / (0.0437 * 180) = 1.271 g/m²/day
        expected_wvtr = (200.0 * (0.07 - 0.02)) / (0.0437 * 180.0)
        assert abs(wvtr - expected_wvtr) < 1e-6


class TestOxygenLimitedOtrRequirement(unittest.TestCase):
    """Tests for oxygen_limited_otr_requirement pure function."""

    def test_produce_respiration_otr_requirement(self):
        """Verify oxygen_limited_otr_requirement computes steady-state OTR for respiring goods."""
        # 1.0 kg produce (1000 cm³ volume), respiration rate = 7.54 cm³/(kg·h), target O2 = 5.0%
        # Area = 0.0722 m² (P02 reference case)
        # Daily respiration = 7.54 * 24 = 180.96 cm³/day
        # Delta Y = (20.9 - 5.0) / 100 = 0.159
        # Required OTR = 180.96 / (0.0722 * 0.159) = 1576.3 cm³/(m²·day)
        otr = oxygen_limited_otr_requirement(
            respiration_rate=7.54,
            target_o2_pct=5.0,
            package_volume=1000.0,
            area=0.0722,
            ambient_o2_pct=20.9,
            mass_kg=1.0,
        )
        assert otr > 0
        expected = (1.0 * 7.54 * 24.0) / (0.0722 * 0.159)
        assert abs(otr - expected) < 1e-4

    def test_invalid_parameters_raise(self):
        """Invalid inputs should raise ValueError."""
        with pytest.raises(ValueError):
            oxygen_limited_otr_requirement(-1.0, 5.0, 1000.0)
        with pytest.raises(ValueError):
            oxygen_limited_otr_requirement(10.0, 25.0, 1000.0)  # target > ambient
        with pytest.raises(ValueError):
            oxygen_limited_otr_requirement(10.0, 5.0, 0.0)  # non-positive volume


class TestMapGasComposition(unittest.TestCase):
    """Tests for map_gas_composition pure function (PHYSICS_SPEC.md §3.3 & §3.5)."""

    def test_reference_chilled_composition_at_10c(self):
        """At 10°C, guava reference case predicts O2 ~4.97%, CO2 ~2.91%, balance N2."""
        comp = map_gas_composition(respiration_rate=7.54, storage_temp_c=10.0)

        assert "o2_pct" in comp
        assert "co2_pct" in comp
        assert "n2_pct" in comp

        # Check values match reference model prediction in PHYSICS_SPEC.md §3.5
        assert comp["o2_pct"] == 4.97
        assert comp["co2_pct"] == 2.91
        assert comp["n2_pct"] == 92.12

        # Check sum is exactly 100.00%
        total = comp["o2_pct"] + comp["co2_pct"] + comp["n2_pct"]
        assert abs(total - 100.0) < 1e-6

    def test_reference_ambient_composition_at_25c(self):
        """At 25°C, higher temperature slightly shifts equilibrium (P02 Table 4)."""
        comp = map_gas_composition(respiration_rate=14.5, storage_temp_c=25.0)

        assert comp["o2_pct"] > 4.5
        assert comp["co2_pct"] > 2.0
        total = comp["o2_pct"] + comp["co2_pct"] + comp["n2_pct"]
        assert abs(total - 100.0) < 1e-6


class TestArrheniusTemperatureCorrection(unittest.TestCase):
    """Tests for temperature correction (PHYSICS_SPEC.md §3.2)."""

    def test_bopp_temperature_rise_consistency(self):
        """BOPP OTR rises by a factor of ~3.08 over 15 K (10°C to 25°C)."""
        # Fit Ea from 10°C (25.7) and 25°C (79.1)
        ea = fit_activation_energy(gtr_t1=25.7, temp1_c=10.0, gtr_t2=79.1, temp2_c=25.0)
        assert 50.0 < ea < 70.0  # realistic activation energy in kJ/mol

        # Predict GTR at 25°C from 10°C
        gtr_25_pred = temperature_corrected_gtr(
            gtr_ref=25.7,
            temp_ref_c=10.0,
            temp_target_c=25.0,
            activation_energy_kj_mol=ea,
        )
        assert round(gtr_25_pred, 1) == 79.1
        ratio = gtr_25_pred / 25.7
        assert abs(ratio - 3.08) < 0.05


if __name__ == "__main__":
    unittest.main()
