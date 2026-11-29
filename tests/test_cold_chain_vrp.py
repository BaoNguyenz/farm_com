"""
Unit test suite for Cold-Chain Vehicle Routing & Reefer Thermal Leakage Engine.
"""

from backend.core.cold_chain_vrp import ColdChainVRPEngine, DeliveryStop


def test_dalat_to_hcmc_route_grade_aaa():
    """Verify standard 300 km Dalat-HCMC express route preserves Grade AAA cold chain."""
    engine = ColdChainVRPEngine()
    stops = [
        DeliveryStop(stop_id="HUB-BAOLOC", distance_km=110.0, demand_kg=400.0, ambient_temp_c=27.0),
        DeliveryStop(stop_id="SGN-AIR-CARGO", distance_km=190.0, demand_kg=800.0, ambient_temp_c=32.0),
    ]

    plan = engine.evaluate_route(stops, setpoint_temp_c=2.0)
    assert plan.total_distance_km == 300.0
    assert plan.total_cargo_kg == 1200.0
    assert plan.reefer_thermal_leakage_kwh > 5.0
    assert plan.arrives_grade_aaa is True
    assert plan.route_status == "GRADE_AAA_COLD_CHAIN_INTACT"


def test_underpowered_reefer_triggers_thermal_drift():
    """Verify underpowered reefer compressor in hot ambient causes Grade AAA breach."""
    engine = ColdChainVRPEngine()
    stops = [
        DeliveryStop(stop_id="STOP-1", distance_km=250.0, demand_kg=500.0, ambient_temp_c=38.0),
        DeliveryStop(stop_id="STOP-2", distance_km=250.0, demand_kg=500.0, ambient_temp_c=38.0),
    ]

    plan = engine.evaluate_route(stops, setpoint_temp_c=2.0, compressor_capacity_w=400.0)
    assert plan.arrives_grade_aaa is False
    assert plan.route_status == "WARNING_REEFER_THERMAL_DRIFT"
