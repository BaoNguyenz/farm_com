"""
Piezoelectric PVDF Raindrop Kinetic Energy Harvester Engine.

Models raindrop terminal-velocity impact on greenhouse roof PVDF piezoelectric
membranes, harvesting micro-watt to watt-scale energy during tropical storms
when solar irradiance is minimal.
"""

from pydantic import BaseModel, Field


class PiezoRainResult(BaseModel):
    """Telemetry output for roof piezoelectric raindrop energy harvesting."""

    rain_rate_mm_h: float = Field(..., description="Rainfall intensity (mm/h)")
    roof_area_m2: float = Field(..., description="Active PVDF piezo roof area (m2)")
    mean_droplet_ke_mj: float = Field(..., description="Impact kinetic energy per drop (mJ)")
    harvested_power_w: float = Field(..., description="Total rectified electrical output (W)")
    storm_backup_active: bool = Field(..., description="True when harvested_power_w >= 8.0 W")
    status: str = Field(..., description="Piezo rain harvester verdict")


class PiezoRainHarvesterEngine:
    """Computes piezoelectric power generation from raindrop kinetic impacts."""

    def harvest_rain_energy(
        self,
        rain_rate_mm_h: float = 28.0,
        roof_area_m2: float = 120.0,
        pvdf_efficiency_pct: float = 18.5,
    ) -> PiezoRainResult:
        """Simulates PVDF membrane raindrop kinetic-to-electrical conversion."""
        droplet_ke_mj = round(min(1.8, 0.25 + rain_rate_mm_h * 0.028), 3)
        raw_power_w = (rain_rate_mm_h / 10.0) * roof_area_m2 * 0.14 * (pvdf_efficiency_pct / 100.0)
        harvested_w = round(raw_power_w, 2)
        storm_backup = harvested_w >= 8.0

        if rain_rate_mm_h < 2.0:
            status = "DRY_STANDBY_IDLE"
        elif storm_backup:
            status = "PIEZO_STORM_POWER_ACTIVE"
        else:
            status = "LIGHT_RAIN_TRICKLE_CHARGE"

        return PiezoRainResult(
            rain_rate_mm_h=round(rain_rate_mm_h, 1),
            roof_area_m2=round(roof_area_m2, 1),
            mean_droplet_ke_mj=droplet_ke_mj,
            harvested_power_w=harvested_w,
            storm_backup_active=storm_backup,
            status=status,
        )
