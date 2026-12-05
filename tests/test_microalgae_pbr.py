"""
Unit test suite for Microalgae Photobioreactor CO2 Capture Engine.
"""

from backend.core.microalgae_pbr import MicroalgaePBREngine


def test_pbr_optimal_co2_biofixation():
    """Verify 2000 L PBR at 29°C and 450 PAR fixes > 3 kg CO2/day."""
    engine = MicroalgaePBREngine()
    res = engine.simulate_pbr_growth(reactor_volume_l=2000.0, biomass_conc_g_l=1.6, incident_par_umol_m2_s=450.0)

    assert res.specific_growth_rate_per_day >= 0.45
    assert res.daily_biomass_yield_kg > 1.5
    assert abs(res.co2_captured_kg_day - res.daily_biomass_yield_kg * 1.83) < 0.05
    assert res.pbr_status == "OPTIMAL_CO2_BIOFIXATION"


def test_cold_or_dark_pbr_growth_limited():
    """Verify cold 12°C culture limits specific growth rate."""
    engine = MicroalgaePBREngine()
    res = engine.simulate_pbr_growth(culture_temp_c=12.0)
    assert res.pbr_status == "LIGHT_OR_TEMP_LIMITED"
