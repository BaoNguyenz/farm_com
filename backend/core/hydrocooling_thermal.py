"""
Post-Harvest Rapid Hydrocooling Thermodynamics & Seven-Eighths Cooling Time Engine.

Models rapid field-heat removal of freshly harvested produce using chilled water:
- Dimensionless temperature ratio Y(t) = j * exp(-C * t).
- Seven-eighths cooling time (t_7/8) where 87.5% of field-to-water temperature delta is removed.
- Sensible cooling thermal load (kWh_th) and vapor-compression chiller electrical demand.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pydantic import BaseModel, Field


class HydrocoolingResult(BaseModel):
    """Thermal and energy performance of a post-harvest hydrocooling batch."""
    produce_mass_kg: float
    initial_pulp_temp_c: float
    water_temp_c: float
    target_pulp_temp_c: float
    seven_eighths_cooling_time_min: float
    actual_cooling_time_min: float
    final_pulp_temp_c: float
    thermal_heat_removed_kwh: float
    chiller_electricity_kwh: float
    field_heat_removed_pct: float = Field(..., ge=0.0, le=100.0)


@dataclass
class HydrocoolingThermalEngine:
    """
    Simulates convective chilled-water hydrocooling and refrigeration loads.
    """

    def simulate_hydrocooling(
        self,
        produce_mass_kg: float = 500.0,
        initial_pulp_temp_c: float = 24.0,
        water_temp_c: float = 1.0,
        cooling_coeff_per_min: float = 0.085,
        lag_factor_j: float = 1.05,
        immersion_time_min: float = 25.0,
        specific_heat_kj_kg_k: float = 3.85,  # Strawberry high-water-content Cp
        chiller_cop: float = 3.2,
    ) -> HydrocoolingResult:
        """
        Computes t_7/8 = ln(8 * j) / C, final pulp temperature, and chiller kWh.
        """
        c = max(0.01, cooling_coeff_per_min)
        t_seven_eighths = math.log(8.0 * lag_factor_j) / c

        y_t = min(1.0, lag_factor_j * math.exp(-c * immersion_time_min))
        delta_t_total = max(0.0, initial_pulp_temp_c - water_temp_c)
        final_pulp = water_temp_c + y_t * delta_t_total
        target_7_8 = water_temp_c + 0.125 * delta_t_total

        heat_removed_kj = produce_mass_kg * specific_heat_kj_kg_k * max(0.0, initial_pulp_temp_c - final_pulp)
        heat_removed_kwh = heat_removed_kj / 3600.0
        chiller_kwh = heat_removed_kwh / max(1.0, chiller_cop)
        pct_removed = (1.0 - y_t) * 100.0

        return HydrocoolingResult(
            produce_mass_kg=produce_mass_kg,
            initial_pulp_temp_c=initial_pulp_temp_c,
            water_temp_c=water_temp_c,
            target_pulp_temp_c=round(target_7_8, 2),
            seven_eighths_cooling_time_min=round(t_seven_eighths, 1),
            actual_cooling_time_min=immersion_time_min,
            final_pulp_temp_c=round(final_pulp, 2),
            thermal_heat_removed_kwh=round(heat_removed_kwh, 2),
            chiller_electricity_kwh=round(chiller_kwh, 2),
            field_heat_removed_pct=round(pct_removed, 1),
        )
