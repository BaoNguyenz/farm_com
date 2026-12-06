"""
Greenhouse Glazing Solar Heat Gain Balance & Evaporative Cooling Savings Engine.

Models thermal load reduction from electrochromic glazing vs standard polyethylene/glass:
- Solar heat gain reduction (kW_th) across greenhouse roof area.
- Pad-and-fan evaporative cooling electricity & water savings.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class GlazingEnergyResult(BaseModel):
    """Thermal and cooling water savings of smart electrochromic glazing."""
    roof_area_m2: float
    solar_heat_blocked_kw: float
    cooling_electricity_saved_kwh_day: float
    evaporative_water_saved_l_day: float
    switching_energy_wh_day: float
    energy_status: str


@dataclass
class GlazingEnergyBalanceEngine:
    """
    Computes greenhouse cooling load reduction from SHGC modulation.
    """

    def evaluate_cooling_savings(
        self,
        roof_area_m2: float = 400.0,
        solar_irradiance_w_m2: float = 820.0,
        shgc_tinted: float = 0.24,
        shgc_baseline: float = 0.72,
        peak_sun_hours: float = 5.0,
    ) -> GlazingEnergyResult:
        """
        Calculates solar heat blocked, chiller/fan kWh saved, and pad-fan water saved.
        """
        delta_shgc = max(0.0, shgc_baseline - shgc_tinted)
        blocked_kw = (roof_area_m2 * solar_irradiance_w_m2 * delta_shgc) / 1000.0
        # Cooling COP ~ 3.2 -> electricity saved
        elec_saved_kwh = (blocked_kw * peak_sun_hours) / 3.2
        # Evaporative pad-fan latent heat of vaporization ~ 0.68 kWh / L
        water_saved_l = (blocked_kw * peak_sun_hours * 0.45) / 0.68
        # Electrochromic switching requires tiny ~ 1.5 Wh/m^2/day
        switch_wh = roof_area_m2 * 1.5

        return GlazingEnergyResult(
            roof_area_m2=roof_area_m2,
            solar_heat_blocked_kw=round(blocked_kw, 1),
            cooling_electricity_saved_kwh_day=round(elec_saved_kwh, 1),
            evaporative_water_saved_l_day=round(water_saved_l, 1),
            switching_energy_wh_day=round(switch_wh, 1),
            energy_status="HIGH_SOLAR_COOLING_SAVINGS" if blocked_kw > 50.0 else "LOW_SOLAR_LOAD",
        )
