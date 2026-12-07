"""
Microwave (2.45 GHz) Soil Dielectric Pest Sterilization Engine.

Models dielectric heating of moist greenhouse substrate beds prior to
transplanting, calculating soil temperature rise, penetration depth, and
beneficial-spore preservation vs pathogen kill.
"""

from pydantic import BaseModel, Field


class MicrowaveSoilResult(BaseModel):
    """Telemetry output for 2.45 GHz microwave soil dielectric sterilization."""

    magnetron_power_kw: float = Field(..., description="2.45 GHz magnetron power (kW)")
    dwell_seconds: float = Field(..., description="Bed irradiation dwell time (s)")
    soil_moisture_pct: float = Field(..., description="Volumetric soil moisture (%)")
    target_soil_temp_c: float = Field(..., description="Achieved top-10cm soil temperature (C)")
    penetration_depth_cm: float = Field(..., description="2.45 GHz dielectric penetration depth (cm)")
    pathogen_sterilized: bool = Field(..., description="True if target_soil_temp_c >= 65.0 C")
    humus_preserved: bool = Field(..., description="True if target_soil_temp_c <= 88.0 C")
    status: str = Field(..., description="Soil sterilization verdict")


class MicrowaveSoilSterilizerEngine:
    """Computes dielectric heating profile for chemical-free soil sanitization."""

    def __init__(self, ambient_soil_temp_c: float = 22.0) -> None:
        self.ambient_soil_temp_c = ambient_soil_temp_c

    def sterilize_bed(
        self,
        magnetron_power_kw: float = 6.0,
        dwell_seconds: float = 42.0,
        soil_moisture_pct: float = 24.0,
    ) -> MicrowaveSoilResult:
        """Simulates 2.45 GHz microwave dielectric heating of top-10cm soil."""
        # Higher moisture absorbs microwaves faster (shallower penetration, faster heating)
        loss_factor = max(0.3, min(1.5, soil_moisture_pct / 22.0))
        penetration_cm = round(max(4.5, 16.5 - soil_moisture_pct * 0.25), 1)
        temp_rise = (magnetron_power_kw * dwell_seconds * loss_factor) / 5.2
        target_temp_c = round(min(115.0, self.ambient_soil_temp_c + temp_rise), 1)

        pathogen_sterilized = target_temp_c >= 65.0
        humus_preserved = target_temp_c <= 88.0

        if not humus_preserved:
            status = "OVERHEATED_HUMUS_PYROLYSIS_RISK"
        elif pathogen_sterilized:
            status = "SOIL_STERILIZED_CHEMICAL_FREE"
        else:
            status = "SUB_PASTEURIZATION_EXTEND_DWELL"

        return MicrowaveSoilResult(
            magnetron_power_kw=round(magnetron_power_kw, 2),
            dwell_seconds=round(dwell_seconds, 1),
            soil_moisture_pct=round(soil_moisture_pct, 1),
            target_soil_temp_c=target_temp_c,
            penetration_depth_cm=penetration_cm,
            pathogen_sterilized=pathogen_sterilized,
            humus_preserved=humus_preserved,
            status=status,
        )
