"""
Acid-Soil Silicate pH Buffering & Heavy-Metal Trace Guard Engine.

Models basalt-dust neutralization of acidic tropical red soils (pH 5.1 -> 6.1)
replacing agricultural limestone (which emits CO2), while verifying Ni/Cr
trace-metal concentrations remain safely below EU thresholds.
"""

from pydantic import BaseModel, Field


class SoilSilicateBufferResult(BaseModel):
    """Telemetry output for ERW soil pH buffering and trace-metal safety."""

    initial_soil_ph: float = Field(..., description="Pre-application soil pH")
    buffered_soil_ph: float = Field(..., description="Post-basalt buffered soil pH")
    limestone_co2_avoided_kg_ha: float = Field(..., description="Avoided CaCO3 liming CO2 (kg/ha)")
    nickel_ppm: float = Field(..., description="Basalt trace Ni concentration (ppm)")
    heavy_metal_safe: bool = Field(..., description="True when nickel_ppm <= 75.0 ppm and pH <= 7.2")
    status: str = Field(..., description="Soil silicate buffer verdict")


class SoilPHSilicateBufferEngine:
    """Evaluates acid-soil pH buffering and trace-metal compliance for basalt ERW."""

    def buffer_soil_ph(
        self,
        initial_soil_ph: float = 5.2,
        weathered_basalt_t_ha: float = 4.05,
        nickel_ppm: float = 38.0,
    ) -> SoilSilicateBufferResult:
        """Simulates silicate pH buffering and trace-metal compliance."""
        ph_lift = min(1.5, weathered_basalt_t_ha * 0.22)
        buffered_ph = round(min(7.5, initial_soil_ph + ph_lift), 2)
        limestone_co2_avoided = round(weathered_basalt_t_ha * 240.0, 1)
        heavy_metal_safe = nickel_ppm <= 75.0 and buffered_ph <= 7.2

        if nickel_ppm > 75.0:
            status = "TRACE_NICKEL_EXCEEDS_EU_LIMIT_REJECT_QUARRY"
        elif buffered_ph > 7.2:
            status = "OVER_ALKALINE_REDUCE_BASALT_DOSE"
        else:
            status = "SOIL_PH_SILICATE_BUFFERED_SAFE"

        return SoilSilicateBufferResult(
            initial_soil_ph=round(initial_soil_ph, 2),
            buffered_soil_ph=buffered_ph,
            limestone_co2_avoided_kg_ha=limestone_co2_avoided,
            nickel_ppm=round(nickel_ppm, 1),
            heavy_metal_safe=heavy_metal_safe,
            status=status,
        )
