"""
Green Hydrogen PEM Water Electrolyzer & Compressed H2 Storage Engine.

Models conversion of surplus agrivoltaic solar electricity into storable Green H2:
- Faraday's Law of electrolysis for H2 mass production (kg/h) and O2 byproduct.
- Stack voltage efficiency & specific electrical energy demand (kWh / kg H2).
- Ideal gas / compressibility-adjusted storage tank pressure (bar).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel


class ElectrolyzerRunResult(BaseModel):
    """Telemetry of a green hydrogen electrolysis batch."""
    surplus_solar_kw: float
    stack_efficiency_lhv_pct: float
    h2_produced_kg: float
    o2_byproduct_kg: float
    water_consumed_liters: float
    tank_pressure_bar: float
    tank_fill_pct: float
    electrolyzer_status: str


@dataclass
class HydrogenElectrolyzerEngine:
    """
    Simulates PEM water electrolysis from surplus agrivoltaic PV power.
    """
    H2_LHV_KWH_PER_KG: ClassVar[float] = 33.33
    STOICHIOMETRIC_WATER_L_PER_KG_H2: ClassVar[float] = 9.0
    MAX_TANK_PRESSURE_BAR: ClassVar[float] = 350.0
    TANK_CAPACITY_KG_H2: ClassVar[float] = 25.0

    def run_electrolysis(
        self,
        surplus_solar_kw: float = 12.0,
        duration_hours: float = 4.0,
        current_h2_stored_kg: float = 8.0,
        stack_efficiency_lhv: float = 0.68,
    ) -> ElectrolyzerRunResult:
        """
        Calculates H2 yield, O2 byproduct (useful for aquaponics/ozone), and tank pressure.
        """
        if surplus_solar_kw < 1.0:
            pressure = (current_h2_stored_kg / self.TANK_CAPACITY_KG_H2) * self.MAX_TANK_PRESSURE_BAR
            return ElectrolyzerRunResult(
                surplus_solar_kw=surplus_solar_kw,
                stack_efficiency_lhv_pct=round(stack_efficiency_lhv * 100.0, 1),
                h2_produced_kg=0.0,
                o2_byproduct_kg=0.0,
                water_consumed_liters=0.0,
                tank_pressure_bar=round(pressure, 1),
                tank_fill_pct=round((current_h2_stored_kg / self.TANK_CAPACITY_KG_H2) * 100.0, 1),
                electrolyzer_status="STANDBY_LOW_SOLAR_SURPLUS",
            )

        energy_kwh = surplus_solar_kw * duration_hours
        kwh_per_kg_h2 = self.H2_LHV_KWH_PER_KG / max(0.4, stack_efficiency_lhv)
        raw_h2_kg = energy_kwh / kwh_per_kg_h2

        headroom_kg = max(0.0, self.TANK_CAPACITY_KG_H2 - current_h2_stored_kg)
        h2_produced = min(raw_h2_kg, headroom_kg)
        o2_byproduct = h2_produced * 8.0  # 16g O / 2g H2 = 8:1 mass ratio
        water_l = h2_produced * self.STOICHIOMETRIC_WATER_L_PER_KG_H2

        new_stored = current_h2_stored_kg + h2_produced
        pressure = (new_stored / self.TANK_CAPACITY_KG_H2) * self.MAX_TANK_PRESSURE_BAR
        fill_pct = (new_stored / self.TANK_CAPACITY_KG_H2) * 100.0

        status = "TANK_FULL_350_BAR" if fill_pct >= 99.5 else "ELECTROLYZING_GREEN_H2"
        return ElectrolyzerRunResult(
            surplus_solar_kw=surplus_solar_kw,
            stack_efficiency_lhv_pct=round(stack_efficiency_lhv * 100.0, 1),
            h2_produced_kg=round(h2_produced, 3),
            o2_byproduct_kg=round(o2_byproduct, 2),
            water_consumed_liters=round(water_l, 2),
            tank_pressure_bar=round(pressure, 1),
            tank_fill_pct=round(fill_pct, 1),
            electrolyzer_status=status,
        )
