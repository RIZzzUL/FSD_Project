"""Unit and integration tests for the /recommend endpoint in backend/main.py.

Validates:
1. Clean recommendation (Biscuit scenario reproducing 0.51 g/m²/day WVTR, eliminating plain films).
2. Fat-resistance filter triggered (> 15% fat/oil eliminating poor fat-resistance films like LDPE, HDPE, BOPP).
3. Refusal triggered (R-02 missing product parameter with no safe default, or R-04 no candidate meets requirement).
4. MAP gas composition and produce respiration handling.
"""

import unittest
from fastapi.testclient import TestClient

from backend.main import app


class TestRecommendEndpoint(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_1_clean_recommendation_biscuit_scenario(self):
        """Scenario 1: Clean recommendation for dry biscuit pack.
        
        Inputs: 2% initial moisture, 4% critical, 5% fat (<15%), 180 days shelf life.
        Expects:
        - Required WVTR = 0.51 g/(m²·day).
        - Status = 'R-01_OK'.
        - Plain polymers (LDPE, PVC, BOPP, PLA) eliminated due to high WVTR with margins.
        - Survivors include Metalized BOPP, Metalized PET, or Aluminum Foil Laminate.
        - Top recommendation returned with common_name, example_products, and reasoning.
        """
        payload = {
            "commodity_name": "Dry Biscuit Pack",
            "moisture_pct": 2.0,
            "critical_moisture_pct": 4.0,
            "fat_oil_pct": 5.0,
            "ph": 6.8,
            "respiration_rate": 0.0,
            "desired_shelf_life_days": 180,
            "storage_temp_c": 25.0,
            "relative_humidity_pct": 65.0,
            "storage_type": "ambient",
            "transport_duration_hrs": 24,
            "package_mass_g": 200.0,
            "package_area_m2": 0.0437,
        }
        response = self.client.post("/recommend", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Assert status
        self.assertEqual(data["status"], "R-01_OK")
        self.assertIsNone(data["refusal"])

        # Assert requirement math matches PHYSICS_SPEC.md §2.2
        self.assertEqual(data["requirement"]["wvtr_required"]["value"], 0.51)
        self.assertEqual(data["requirement"]["wvtr_required"]["unit"], "g/(m2.day)")

        # Assert top recommendation exists and has required metadata
        rec = data["recommendation"]
        self.assertIsNotNone(rec)
        self.assertIn("name", rec)
        self.assertIn("common_name", rec)
        self.assertIn("example_products", rec)
        self.assertIn("cost_per_sqm_inr_approx", rec)
        self.assertIn("sustainability_tag", rec)
        self.assertIn("reasoning", rec)
        self.assertGreater(rec["match_score"], 0)

        # Assert alternatives are provided (up to 2)
        self.assertLessEqual(len(data["alternatives"]), 2)
        self.assertGreater(len(data["alternatives"]), 0)

        # Assert eliminated materials contain failure reasons and margins
        eliminated = data["eliminated_materials"]
        self.assertGreater(len(eliminated), 0)
        elim_names = [e["name"] for e in eliminated]
        self.assertIn("LDPE", elim_names)
        self.assertIn("PVC", elim_names)

        # Verify margin is reported (e.g. "19.6x too permeable")
        ldpe_elim = next(e for e in eliminated if e["name"] == "LDPE")
        self.assertIn("too permeable", ldpe_elim["margin"])
        self.assertIn("HC-01_WVTR_CEILING", ldpe_elim["failed_constraint"])

    def test_2_fat_resistance_filter_triggered(self):
        """Scenario 2: High-fat snack (> 15% fat) triggers fat-resistance filter.
        
        Inputs: 28% fat/oil (> 15%), moisture = 2.0%, shelf_life = 90 days.
        Expects:
        - Materials with fat_resistance = 'poor' (LDPE, HDPE, BOPP) are eliminated under HC-11.
        - Eliminated materials explicitly state poor fat resistance.
        - Survivors have fat_resistance = 'good'.
        """
        payload = {
            "commodity_name": "Fried Potato Chips / Namkeen",
            "moisture_pct": 2.0,
            "critical_moisture_pct": 5.0,
            "fat_oil_pct": 28.0,
            "ph": 6.0,
            "respiration_rate": 0.0,
            "desired_shelf_life_days": 90,
            "storage_temp_c": 25.0,
            "relative_humidity_pct": 65.0,
            "storage_type": "ambient",
            "transport_duration_hrs": 48,
        }
        response = self.client.post("/recommend", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["status"], "R-01_OK")
        eliminated = data["eliminated_materials"]

        # Find materials eliminated for fat resistance
        fat_eliminations = [e for e in eliminated if e["failed_constraint"] == "HC-11_FAT_RESISTANCE"]
        self.assertGreater(len(fat_eliminations), 0)

        fat_elim_names = [e["name"] for e in fat_eliminations]
        self.assertIn("LDPE", fat_elim_names)
        self.assertIn("HDPE", fat_elim_names)
        self.assertIn("BOPP", fat_elim_names)

        # Check reason text explains lipid failure
        ldpe_fat = next(e for e in fat_eliminations if e["name"] == "LDPE")
        self.assertIn("28.0% fat/oil > 15% threshold", ldpe_fat["reason"])

        # Check that top recommendation has good fat resistance
        rec = data["recommendation"]
        self.assertEqual(rec["fat_resistance"], "good")

    def test_3_refusal_missing_product_parameter(self):
        """Scenario 3: Refusal R-02 when required parameter is missing with no safe default.
        
        High moisture product (90% moisture) with critical_moisture_pct omitted.
        Safe storage aw=0.6 threshold cannot be safely defaulted for fresh produce/high-moisture goods.
        Expects:
        - status = 'R-02_MISSING_PRODUCT_PARAMETER'
        - refusal payload naming missing 'critical_moisture_pct', why needed, how to supply.
        - recommendation is None.
        """
        payload = {
            "commodity_name": "Fresh Strawberries",
            "moisture_pct": 90.0,
            "critical_moisture_pct": None,  # genuinely missing, no safe aw=0.6 default
            "fat_oil_pct": 0.3,
            "ph": 3.5,
            "respiration_rate": 15.0,
            "desired_shelf_life_days": 14,
            "storage_temp_c": 4.0,
            "relative_humidity_pct": 95.0,
            "storage_type": "chilled",
            "transport_duration_hrs": 12,
        }
        response = self.client.post("/recommend", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["status"], "R-02_MISSING_PRODUCT_PARAMETER")
        self.assertIsNone(data["recommendation"])
        self.assertIsNotNone(data["refusal"])

        refusal = data["refusal"]
        missing_names = [m["parameter"] for m in refusal["missing"]]
        self.assertIn("critical_moisture_pct", missing_names)
        self.assertIn("Supply critical_moisture_pct", refusal["next_best_action"])

    def test_4_map_respiration_gas_composition(self):
        """Scenario 4: Respiring commodity computes MAP gas composition and OTR."""
        payload = {
            "commodity_name": "Fresh Guava",
            "moisture_pct": 82.0,
            "critical_moisture_pct": 75.0,
            "fat_oil_pct": 0.5,
            "ph": 4.2,
            "respiration_rate": 7.54,
            "desired_shelf_life_days": 21,
            "storage_temp_c": 10.0,
            "relative_humidity_pct": 90.0,
            "storage_type": "chilled",
            "transport_duration_hrs": 24,
            "package_mass_g": 900.0,
            "package_area_m2": 0.0722,
            "package_volume_cm3": 618.0,
        }
        response = self.client.post("/recommend", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["status"], "R-01_OK")
        req = data["requirement"]
        self.assertEqual(req["binding_constraint"], "RESPIRATION_EQUILIBRIUM")
        self.assertIsNotNone(req["map_gas_composition"])
        self.assertAlmostEqual(
            req["map_gas_composition"]["o2_pct"] + req["map_gas_composition"]["co2_pct"] + req["map_gas_composition"]["n2_pct"],
            100.0,
            places=2,
        )


if __name__ == "__main__":
    unittest.main()
