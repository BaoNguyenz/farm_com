"""
Unit test suite for Rhizosphere Ultra-Low-Power MPPT Harvester Engine.
"""

from backend.core.rhizosphere_harvester import RhizosphereHarvesterEngine


def test_battery_free_lorawan_autonomy():
    """Verify Plant-MFC power sustains 96 LoRaWAN packets/day with huge surplus."""
    engine = RhizosphereHarvesterEngine()
    res = engine.evaluate_sensor_autonomy(mfc_power_mw=200.0, lorawan_packets_per_day=96)

    assert res.harvested_energy_j_day > res.node_energy_demand_j_day
    assert res.battery_free_sustainable is True


def test_insufficient_mfc_power_fails_autonomy():
    """Verify near-zero MFC input cannot sustain high packet rate."""
    engine = RhizosphereHarvesterEngine()
    res = engine.evaluate_sensor_autonomy(mfc_power_mw=0.1, lorawan_packets_per_day=200)
    assert res.battery_free_sustainable is False
