"""
Unit tests for Supercapacitor-Buffered Self-Powered LoRaWAN Sensor Node.
"""

from backend.core.supercap_sensor_node import SupercapSensorNodeEngine


def test_supercap_node_full_rate_online():
    """29.9 mW for 0.5h charges 1.5F supercap above 2.9V for full-rate LoRaWAN."""
    engine = SupercapSensorNodeEngine()
    res = engine.evaluate_node_budget(harvested_power_mw=29.9, capacitance_f=1.5, charge_hours=0.5)
    assert res.mesh_online is True
    assert res.voltage_v >= 2.9
    assert res.tx_packets_supported >= 50
    assert res.status == "FULL_RATE_LORAWAN_MESH_ONLINE"


def test_supercap_node_brown_out_sleep():
    """Very low harvested power triggers brown-out deep sleep charging."""
    engine = SupercapSensorNodeEngine()
    res = engine.evaluate_node_budget(harvested_power_mw=1.5, capacitance_f=1.5, charge_hours=0.2)
    assert res.mesh_online is False
    assert res.status == "BROWN_OUT_DEEP_SLEEP_CHARGING"
