"""
Unit tests for Soil Electro-Osmotic Desalination Engine.
"""

from backend.core.electro_osmosis_desalination import ElectroOsmosisDesalinationEngine


def test_electro_osmosis_nominal_desalination():
    """1.4 V/cm for 8h lowers saline 4.8 dS/m soil below 2.2 dS/m safely."""
    engine = ElectroOsmosisDesalinationEngine()
    res = engine.desalinate_root_zone(voltage_gradient_v_cm=1.4, initial_ec_ds_m=4.8, treatment_hours=8.0)
    assert res.desalination_safe is True
    assert res.post_treatment_ec_ds_m <= 2.2
    assert res.freshwater_saved_pct >= 60.0
    assert res.status == "ELECTRO_OSMOSIS_DESALINATED_SAFE"


def test_electro_osmosis_excess_voltage_alarm():
    """Voltage gradient > 2.2 V/cm risks electrolysis pH extremes."""
    engine = ElectroOsmosisDesalinationEngine()
    res = engine.desalinate_root_zone(voltage_gradient_v_cm=3.0, initial_ec_ds_m=4.8, treatment_hours=8.0)
    assert res.desalination_safe is False
    assert res.status == "ELECTROLYSIS_PH_EXTREME_LOWER_VOLTAGE"
