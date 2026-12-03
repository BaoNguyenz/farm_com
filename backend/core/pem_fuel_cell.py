"""
PEM Fuel Cell Microgrid Backup & Waste Heat Recovery Engine.

Models conversion of stored Green H2 back into electricity + thermal heat during
EVN peak tariff hours or grid blackouts:
- Electrical stack efficiency (50-58% LHV) and CHP waste heat recovery (32%).
- Hydrogen mass consumption (kg/h) and remaining tank autonomy hours.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel


class FuelCellDispatchResult(BaseModel):
    """Electrical and thermal output of the PEM Fuel Cell."""
    requested_load_kw: float
    electrical_output_kw: float
    thermal_heat_recovered_kw: float
    h2_consumed_kg_h: float
    electrical_efficiency_pct: float
    remaining_autonomy_hours: float
    fuel_cell_status: str


@dataclass
class PEMFuelCellEngine:
    """
    Simulates PEM Fuel Cell power generation and waste heat recovery.
    """
    H2_LHV_KWH_PER_KG: ClassVar[float] = 33.33

    def dispatch_fuel_cell(
        self,
        load_kw: float = 6.0,
        stored_h2_kg: float = 12.0,
        electrical_efficiency: float = 0.54,
        thermal_recovery_efficiency: float = 0.30,
    ) -> FuelCellDispatchResult:
        """
        Dispatches PEM fuel cell to meet microgrid load and recovers low-grade heat.
        """
        if stored_h2_kg <= 0.2 or load_kw <= 0.0:
            return FuelCellDispatchResult(
                requested_load_kw=load_kw,
                electrical_output_kw=0.0,
                thermal_heat_recovered_kw=0.0,
                h2_consumed_kg_h=0.0,
                electrical_efficiency_pct=round(electrical_efficiency * 100.0, 1),
                remaining_autonomy_hours=0.0,
                fuel_cell_status="H2_RESERVE_DEPLETED" if stored_h2_kg <= 0.2 else "IDLE_NO_LOAD",
            )

        fuel_input_kw = load_kw / max(0.35, electrical_efficiency)
        h2_rate_kg_h = fuel_input_kw / self.H2_LHV_KWH_PER_KG
        heat_kw = fuel_input_kw * thermal_recovery_efficiency
        autonomy_h = stored_h2_kg / h2_rate_kg_h

        return FuelCellDispatchResult(
            requested_load_kw=load_kw,
            electrical_output_kw=round(load_kw, 2),
            thermal_heat_recovered_kw=round(heat_kw, 2),
            h2_consumed_kg_h=round(h2_rate_kg_h, 3),
            electrical_efficiency_pct=round(electrical_efficiency * 100.0, 1),
            remaining_autonomy_hours=round(autonomy_h, 1),
            fuel_cell_status="GENERATING_ZERO_EMISSION_POWER",
        )
