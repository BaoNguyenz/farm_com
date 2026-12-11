"""
Phase-Change Material (PCM) Latent Heat Thermal Battery Engine.

Models 24 C bio-based paraffin / salt-hydrate PCM wall panels absorbing
excess daytime solar heat (latent heat ~195 kJ/kg) and discharging it
isothermally at night to stabilize greenhouse air temperature.
"""

from pydantic import BaseModel, Field


class PCMBatteryResult(BaseModel):
    """Telemetry output for greenhouse PCM latent heat battery."""

    pcm_mass_kg: float = Field(..., description="Installed PCM panel mass (kg)")
    melt_temp_c: float = Field(..., description="PCM phase-transition temperature (C)")
    ambient_temp_c: float = Field(..., description="Current greenhouse air temperature (C)")
    state_of_charge_pct: float = Field(..., description="Liquid-phase latent heat SoC (%)")
    stored_latent_kwh: float = Field(..., description="Stored latent thermal energy (kWh)")
    peak_temp_shaved_c: float = Field(..., description="Daytime peak temperature reduction (C)")
    pcm_active: bool = Field(..., description="True when 5% <= state_of_charge_pct <= 98%")
    status: str = Field(..., description="PCM thermal battery verdict")


class PCMThermalBatteryEngine:
    """Computes latent heat storage and isothermal buffering for PCM panels."""

    def __init__(self, latent_heat_kj_kg: float = 195.0) -> None:
        self.latent_heat_kj_kg = latent_heat_kj_kg

    def evaluate_pcm_battery(
        self,
        pcm_mass_kg: float = 1200.0,
        melt_temp_c: float = 24.0,
        ambient_temp_c: float = 28.5,
        initial_soc_pct: float = 40.0,
    ) -> PCMBatteryResult:
        """Simulates PCM melting/freezing thermal storage."""
        delta_t = ambient_temp_c - melt_temp_c
        soc = round(min(100.0, max(0.0, initial_soc_pct + delta_t * 8.5)), 1)
        max_kwh = (pcm_mass_kg * self.latent_heat_kj_kg) / 3600.0
        stored_kwh = round(max_kwh * (soc / 100.0), 2)
        shaved_c = round(max(0.0, delta_t * 0.62), 1)
        pcm_active = 5.0 <= soc <= 98.0

        if soc >= 98.0:
            status = "PCM_FULLY_MELTED_SATURATED_VENTILATE"
        elif soc <= 5.0:
            status = "PCM_DEPLETED_ENGAGE_BACKUP_HEATER"
        else:
            status = "PCM_LATENT_BUFFER_ACTIVE"

        return PCMBatteryResult(
            pcm_mass_kg=round(pcm_mass_kg, 1),
            melt_temp_c=round(melt_temp_c, 1),
            ambient_temp_c=round(ambient_temp_c, 1),
            state_of_charge_pct=soc,
            stored_latent_kwh=stored_kwh,
            peak_temp_shaved_c=shaved_c,
            pcm_active=pcm_active,
            status=status,
        )
