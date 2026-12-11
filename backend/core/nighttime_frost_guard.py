"""
Nighttime Frost & Chilling-Injury Latent Heat Guard Engine.

Models nighttime freezing discharge of PCM thermal batteries to keep highland
greenhouse air temperature above 14 C without fossil-fuel space heaters.
"""

from pydantic import BaseModel, Field


class FrostGuardResult(BaseModel):
    """Telemetry output for nighttime PCM latent heat discharge."""

    outside_night_temp_c: float = Field(..., description="External highland night temperature (C)")
    stored_latent_kwh: float = Field(..., description="Available PCM latent heat reserve (kWh)")
    predicted_indoor_temp_c: float = Field(..., description="Buffered indoor minimum temperature (C)")
    night_heating_hours_covered: float = Field(..., description="Hours of passive heating autonomy (h)")
    chilling_injury_prevented: bool = Field(..., description="True when predicted_indoor_temp_c >= 14.0 C")
    status: str = Field(..., description="Nighttime frost guard verdict")


class NighttimeFrostGuardEngine:
    """Computes nighttime indoor thermal floor from PCM latent heat release."""

    def guard_nighttime_temp(
        self,
        outside_night_temp_c: float = 9.5,
        stored_latent_kwh: float = 50.8,
        greenhouse_loss_kw: float = 4.2,
    ) -> FrostGuardResult:
        """Evaluates passive PCM discharge autonomy during cold highland nights."""
        autonomy_hours = round(stored_latent_kwh / max(0.5, greenhouse_loss_kw), 1)
        temp_lift_c = min(9.5, (stored_latent_kwh / 50.0) * 7.2)
        indoor_temp_c = round(outside_night_temp_c + temp_lift_c, 1)
        chilling_prevented = indoor_temp_c >= 14.0

        if not chilling_prevented:
            status = "CHILLING_RISK_SUPPLEMENTAL_HEAT_NEEDED"
        elif autonomy_hours >= 10.0:
            status = "NIGHTTIME_PASSIVE_PCM_PROTECTED"
        else:
            status = "PARTIAL_NIGHT_AUTONOMY"

        return FrostGuardResult(
            outside_night_temp_c=round(outside_night_temp_c, 1),
            stored_latent_kwh=round(stored_latent_kwh, 2),
            predicted_indoor_temp_c=indoor_temp_c,
            night_heating_hours_covered=autonomy_hours,
            chilling_injury_prevented=chilling_prevented,
            status=status,
        )
