"""
Enhanced Rock Weathering (ERW) Crushed Basalt Dissolution Engine.

Models silicate mineral weathering kinetics of finely ground basalt rock dust
(P80 <= 100 um) applied to tropical highland soils, releasing plant-available
silicon (Si), calcium (Ca2+), and magnesium (Mg2+) while drawing down CO2.
"""

from pydantic import BaseModel, Field


class BasaltWeatheringResult(BaseModel):
    """Telemetry output for Enhanced Rock Weathering basalt dissolution."""

    basalt_dose_t_ha: float = Field(..., description="Crushed basalt application rate (t/ha)")
    particle_p80_um: float = Field(..., description="80%-passing grain size (um)")
    annual_weathering_pct: float = Field(..., description="Annual silicate dissolution fraction (%)")
    silica_released_kg_ha: float = Field(..., description="Plant-available SiO2 released (kg/ha/yr)")
    ca_mg_released_kg_ha: float = Field(..., description="Base cations Ca+Mg released (kg/ha/yr)")
    grain_size_optimal: bool = Field(..., description="True when particle_p80_um <= 120.0 um")
    status: str = Field(..., description="Basalt weathering verdict")


class BasaltRockWeatheringEngine:
    """Computes silicate dissolution and mineral nutrient release from basalt dust."""

    def weather_basalt(
        self,
        basalt_dose_t_ha: float = 25.0,
        particle_p80_um: float = 85.0,
        soil_moisture_factor: float = 1.0,
    ) -> BasaltWeatheringResult:
        """Simulates annual basalt silicate dissolution in tropical soil."""
        grain_optimal = particle_p80_um <= 120.0
        size_factor = min(1.3, 95.0 / max(20.0, particle_p80_um))
        annual_pct = round(min(28.0, 14.5 * size_factor * soil_moisture_factor), 1)
        weathered_t = basalt_dose_t_ha * (annual_pct / 100.0)

        silica_kg = round(weathered_t * 460.0, 1)  # ~46% SiO2 in basalt
        ca_mg_kg = round(weathered_t * 145.0, 1)

        status = "BASALT_ERW_DISSOLUTION_OPTIMAL" if grain_optimal else "COARSE_GRAIN_REGRIND_BASALT"

        return BasaltWeatheringResult(
            basalt_dose_t_ha=round(basalt_dose_t_ha, 1),
            particle_p80_um=round(particle_p80_um, 1),
            annual_weathering_pct=annual_pct,
            silica_released_kg_ha=silica_kg,
            ca_mg_released_kg_ha=ca_mg_kg,
            grain_size_optimal=grain_optimal,
            status=status,
        )
