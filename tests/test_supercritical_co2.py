"""
Unit test suite for Supercritical CO2 Botanical Extraction Engine.
"""

from backend.core.supercritical_co2 import SupercriticalCO2Engine


def test_supercritical_co2_extraction_yield():
    """Verify 240 bar / 45°C achieves supercritical phase and high extract yield."""
    engine = SupercriticalCO2Engine()
    res = engine.simulate_extraction(pressure_bar=240.0, temperature_c=45.0, feedstock_mass_kg=10.0)

    assert res.is_supercritical_phase is True
    assert res.co2_density_kg_m3 > 650.0
    assert res.extract_yield_g > 100.0
    assert res.extractor_status == "SUPERCRITICAL_EXTRACTION_ACTIVE"


def test_subcritical_pressure_halts_extraction():
    """Verify pressure below 73.8 bar is subcritical with zero yield."""
    engine = SupercriticalCO2Engine()
    res = engine.simulate_extraction(pressure_bar=50.0, temperature_c=25.0)
    assert res.is_supercritical_phase is False
    assert res.extract_yield_g == 0.0
