"""
Diurnal Thermal Peak-Shaving & HVAC kWh Shift Engine.

Quantifies daytime cooling load shaved and nighttime heating kWh shifted
by PCM latent heat storage, computing net grid-power and CO2 savings.
"""

from pydantic import BaseModel, Field


class DiurnalShiftResult(BaseModel):
    """Telemetry output for diurnal PCM thermal energy shifting."""

    stored_latent_kwh: float = Field(..., description="Daily shifted latent heat (kWh)")
    cop_hvac_baseline: float = Field(..., description="Baseline HVAC COP")
    grid_electricity_saved_kwh: float = Field(..., description="Avoided grid electricity (kWh/day)")
    diurnal_amplitude_reduced_c: float = Field(..., description="Day-night temp swing reduction (C)")
    co2_avoided_kg_day: float = Field(..., description="Avoided grid CO2 emissions (kg/day)")
    shift_effective: bool = Field(..., description="True when grid_electricity_saved_kwh >= 15.0")
    status: str = Field(..., description="Diurnal heat shift verdict")


class DiurnalHeatShifterEngine:
    """Computes daily HVAC kWh and CO2 offset from PCM diurnal thermal shifting."""

    def compute_diurnal_shift(
        self,
        stored_latent_kwh: float = 50.8,
        peak_temp_shaved_c: float = 2.8,
        cop_hvac_baseline: float = 2.6,
    ) -> DiurnalShiftResult:
        """Calculates avoided cooling + heating grid electricity."""
        # Shifted thermal energy offsets both daytime cooling and nighttime heating
        electrical_saved = round((stored_latent_kwh * 1.4) / max(1.0, cop_hvac_baseline), 2)
        amplitude_reduced = round(peak_temp_shaved_c * 2.1, 1)
        co2_avoided = round(electrical_saved * 0.68, 2)
        shift_effective = electrical_saved >= 15.0

        status = "DIURNAL_THERMAL_SHIFT_OPTIMAL" if shift_effective else "LOW_THERMAL_SHIFT"

        return DiurnalShiftResult(
            stored_latent_kwh=round(stored_latent_kwh, 2),
            cop_hvac_baseline=round(cop_hvac_baseline, 2),
            grid_electricity_saved_kwh=electrical_saved,
            diurnal_amplitude_reduced_c=amplitude_reduced,
            co2_avoided_kg_day=co2_avoided,
            shift_effective=shift_effective,
            status=status,
        )
