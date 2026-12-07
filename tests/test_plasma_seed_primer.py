"""
Unit tests for Cold Atmospheric Plasma (CAP) Seed Priming Engine.
"""

from backend.core.plasma_seed_primer import PlasmaSeedPrimerEngine


def test_cap_optimal_seed_priming():
    """45s CAP at 31.5C boosts germination and hydrophilicity safely."""
    engine = PlasmaSeedPrimerEngine()
    res = engine.prime_seeds(crop_species="Fragaria_ananassa", exposure_seconds=45.0, gas_temperature_c=31.5)
    assert res.embryo_thermal_safe is True
    assert res.germination_boost_pct > 10.0
    assert res.water_contact_angle_deg < 45.0
    assert res.status == "OPTIMAL_CAP_PRIMING"


def test_cap_thermal_damage_abort():
    """Gas temperature > 40C triggers thermal embryo damage abort."""
    engine = PlasmaSeedPrimerEngine()
    res = engine.prime_seeds(exposure_seconds=45.0, gas_temperature_c=52.0)
    assert res.embryo_thermal_safe is False
    assert res.germination_boost_pct < 0.0
    assert res.status == "THERMAL_EMBRYO_DAMAGE_ABORT"
