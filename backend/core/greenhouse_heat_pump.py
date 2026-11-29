"""
Greenhouse Ground-Source Heat Pump (GSHP) & Nocturnal Frost Protection Engine.

Models vapor-compression heat pump coupled to geothermal borehole loop:
- Carnot-scaled heating Coefficient of Performance (COP).
- Electrical compressor power vs resistive heater energy savings.
- Nocturnal greenhouse envelope heat-loss balancing to prevent frost damage.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel


class HeatPumpDispatchResult(BaseModel):
    """Thermal and electrical output of the greenhouse geothermal heat pump."""
    outside_temp_c: float
    target_greenhouse_temp_c: float
    greenhouse_heat_loss_w: float
    heat_pump_cop: float
    geothermal_heat_extracted_w: float
    compressor_power_w: float
    resistive_heater_power_w: float
    electricity_savings_pct: float
    frost_protected: bool


@dataclass
class GreenhouseHeatPumpEngine:
    """
    Evaluates GSHP COP, nocturnal heating load, and electric savings vs resistive heaters.
    """
    CARNOT_EFFICIENCY_FACTOR: ClassVar[float] = 0.52

    def evaluate_nocturnal_heating(
        self,
        outside_temp_c: float = 4.0,
        target_greenhouse_temp_c: float = 14.0,
        greenhouse_ua_w_k: float = 1150.0,
        source_fluid_temp_c: float = 11.5,
        supply_air_temp_c: float = 35.0,
    ) -> HeatPumpDispatchResult:
        """
        Calculates greenhouse heat demand, GSHP COP, and compressor draw.
        """
        heat_loss_w = max(0.0, greenhouse_ua_w_k * (target_greenhouse_temp_c - outside_temp_c))
        t_cond_k = supply_air_temp_c + 273.15
        t_evap_k = source_fluid_temp_c + 273.15
        delta_t_lift = max(5.0, t_cond_k - t_evap_k)

        cop_carnot = t_cond_k / delta_t_lift
        cop_actual = max(2.2, min(5.5, self.CARNOT_EFFICIENCY_FACTOR * cop_carnot))

        comp_w = heat_loss_w / cop_actual
        geo_w = heat_loss_w - comp_w
        savings_pct = ((heat_loss_w - comp_w) / heat_loss_w * 100.0) if heat_loss_w > 0 else 0.0

        return HeatPumpDispatchResult(
            outside_temp_c=outside_temp_c,
            target_greenhouse_temp_c=target_greenhouse_temp_c,
            greenhouse_heat_loss_w=round(heat_loss_w, 1),
            heat_pump_cop=round(cop_actual, 2),
            geothermal_heat_extracted_w=round(geo_w, 1),
            compressor_power_w=round(comp_w, 1),
            resistive_heater_power_w=round(heat_loss_w, 1),
            electricity_savings_pct=round(savings_pct, 1),
            frost_protected=target_greenhouse_temp_c >= 10.0,
        )
