"""
Unit test suite for PEM Fuel Cell Microgrid Backup Engine.
"""

from backend.core.pem_fuel_cell import PEMFuelCellEngine


def test_pem_fuel_cell_generation_and_heat_recovery():
    """Verify 6 kW load generates zero-emission power, recovers heat, and estimates autonomy."""
    engine = PEMFuelCellEngine()
    res = engine.dispatch_fuel_cell(load_kw=6.0, stored_h2_kg=12.0)

    assert res.electrical_output_kw == 6.0
    assert res.thermal_heat_recovered_kw > 2.5
    assert res.h2_consumed_kg_h < 0.4
    assert res.remaining_autonomy_hours > 25.0
    assert res.fuel_cell_status == "GENERATING_ZERO_EMISSION_POWER"


def test_depleted_h2_reserve_halts_fuel_cell():
    """Verify depleted H2 reserve (< 0.2 kg) halts generation safely."""
    engine = PEMFuelCellEngine()
    res = engine.dispatch_fuel_cell(load_kw=6.0, stored_h2_kg=0.1)
    assert res.electrical_output_kw == 0.0
    assert res.fuel_cell_status == "H2_RESERVE_DEPLETED"
