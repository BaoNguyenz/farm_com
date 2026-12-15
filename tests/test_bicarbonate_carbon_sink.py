"""
Unit tests for Bicarbonate Inorganic Carbon Sequestration Engine.
"""

from backend.core.bicarbonate_carbon_sink import BicarbonateCarbonSinkEngine


def test_bicarbonate_cdr_net_positive():
    """25 t/ha basalt at 35 km haul achieves net positive > 0.5 tCO2/ha/yr."""
    engine = BicarbonateCarbonSinkEngine()
    res = engine.compute_cdr_sink(basalt_dose_t_ha=25.0, annual_weathering_pct=16.2, haul_distance_km=35.0)
    assert res.cdr_net_positive is True
    assert res.net_cdr_tco2_ha > 0.5
    assert res.permanence_years == 10_000
    assert res.status == "ERW_BICARBONATE_CDR_VERIFIED"


def test_bicarbonate_cdr_long_haul_penalty():
    """Excessive 2,500 km haul distance erodes net CDR below 0.5 tCO2/ha."""
    engine = BicarbonateCarbonSinkEngine()
    res = engine.compute_cdr_sink(basalt_dose_t_ha=25.0, annual_weathering_pct=16.2, haul_distance_km=2500.0)
    assert res.cdr_net_positive is False
    assert res.status == "HIGH_HAUL_PENALTY_REDUCE_DISTANCE"
