"""
Unit test suite for Closed-Loop Geothermal Borehole Heat Exchanger Engine.
"""

from backend.core.geothermal_borehole import GeothermalBoreholeEngine


def test_dalat_basalt_borehole_heat_extraction():
    """Verify 2x100m boreholes extract 8.5 kW without ground freeze risk."""
    engine = GeothermalBoreholeEngine()
    state = engine.simulate_borehole_loop(
        borehole_depth_m=100.0,
        num_boreholes=2,
        heat_extraction_w=8500.0,
        undisturbed_ground_temp_c=18.5,
    )

    assert state.specific_extraction_w_per_m == 42.5
    assert state.loop_fluid_entering_hp_temp_c > 8.0
    assert state.ground_freeze_risk is False


def test_excessive_extraction_triggers_freeze_risk():
    """Verify undersized borehole under heavy load flags ground_freeze_risk."""
    engine = GeothermalBoreholeEngine()
    state = engine.simulate_borehole_loop(
        borehole_depth_m=30.0,
        num_boreholes=1,
        heat_extraction_w=12000.0,
        undisturbed_ground_temp_c=12.0,
    )

    assert state.loop_fluid_leaving_hp_temp_c < 2.0
    assert state.ground_freeze_risk is True
