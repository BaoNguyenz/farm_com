"""
Unit test suite for Granier Thermal Dissipation Sap Flow Engine.
"""

from backend.core.sap_flow_granier import SapFlowGranierEngine


def test_active_daytime_sap_flow():
    """Verify active transpiration yields J_s > 50 g/m2/s without stomatal closure."""
    engine = SapFlowGranierEngine()
    res = engine.compute_sap_flow(delta_t_max_c=12.5, delta_t_measured_c=7.2)

    assert res.sap_flux_density_g_m2_s > 50.0
    assert res.plant_transpiration_l_day > 3.0
    assert res.stomatal_closure_stress is False


def test_stomatal_shutdown_near_dt_max():
    """Verify dT close to dT_max flags stomatal_closure_stress."""
    engine = SapFlowGranierEngine()
    res = engine.compute_sap_flow(delta_t_max_c=12.5, delta_t_measured_c=11.8)
    assert res.stomatal_closure_stress is True
