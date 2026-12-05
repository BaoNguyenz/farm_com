"""
Unit test suite for Plant-MFC Bio-Electricity Engine.
"""

from backend.core.plant_mfc_electrochem import PlantMFCElectrochemEngine


def test_wet_rhizosphere_plant_mfc_power():
    """Verify wet rhizosphere at 650 PAR yields > 80 mW/m2 and active biofilm."""
    engine = PlantMFCElectrochemEngine()
    res = engine.simulate_plant_mfc(anode_area_m2=25.0, par_umol_m2_s=650.0, soil_moisture_pct=78.0)

    assert res.open_circuit_voltage_v > 0.55
    assert res.power_density_mw_m2 > 80.0
    assert res.biofilm_active is True
    assert res.mfc_status == "ACTIVE_BIO_ELECTRICITY"


def test_dry_soil_dormant_mfc():
    """Verify dry soil (< 45% moisture) drops power and marks dormant."""
    engine = PlantMFCElectrochemEngine()
    res = engine.simulate_plant_mfc(soil_moisture_pct=30.0)
    assert res.biofilm_active is False
    assert res.mfc_status == "DORMANT_DRY_SOIL"
