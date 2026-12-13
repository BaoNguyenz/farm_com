"""
Unit tests for In-Pipe Micro-Hydro Vortex Turbine Engine.
"""

from backend.core.inpipe_micro_hydro import InPipeMicroHydroEngine


def test_inpipe_hydro_optimal_recovery():
    """8.5 L/s with 30m excess head recovers > 1,500 W cleanly."""
    engine = InPipeMicroHydroEngine()
    res = engine.recover_pipe_energy(flow_rate_l_s=8.5, total_head_m=48.0, required_downstream_head_m=18.0)
    assert res.downstream_pressure_ok is True
    assert res.recovered_power_w >= 1500.0
    assert res.daily_energy_kwh >= 15.0
    assert res.status == "MICRO_HYDRO_RECOVERY_OPTIMAL"


def test_inpipe_hydro_low_downstream_pressure_bypass():
    """Downstream head < 12m triggers turbine bypass."""
    engine = InPipeMicroHydroEngine()
    res = engine.recover_pipe_energy(required_downstream_head_m=8.0)
    assert res.downstream_pressure_ok is False
    assert res.status == "LOW_DOWNSTREAM_PRESSURE_BYPASS"
