"""
Unit test suite for Autocatalytic Ethylene Ripening & 1-MCP Inhibition Engine.
"""

from backend.core.ethylene_kinetics import EthyleneKineticsEngine


def test_1mcp_suppresses_ethylene_and_preserves_firmness():
    """Verify 1-MCP treatment at 4°C keeps ethylene low and firmness > 15 N."""
    engine = EthyleneKineticsEngine()
    res = engine.simulate_ethylene_state(storage_temp_c=4.0, storage_days=5.0, one_mcp_treated=True)

    assert res.chamber_ethylene_ppm < 0.5
    assert res.firmness_newtons >= 15.0
    assert res.ripening_accelerated_risk is False
    assert res.ripening_status == "DORMANT_1MCP_PROTECTED"


def test_warm_untreated_storage_triggers_ethylene_surge():
    """Verify warm (18°C) untreated storage causes ethylene surge and softening."""
    engine = EthyleneKineticsEngine()
    res = engine.simulate_ethylene_state(storage_temp_c=18.0, storage_days=7.0, one_mcp_treated=False)

    assert res.chamber_ethylene_ppm > 1.2
    assert res.ripening_accelerated_risk is True
    assert res.ripening_status == "WARNING_ETHYLENE_SURGE_RIPENING"
