"""
Leaf-Sway Triboelectric Nanogenerator (TENG) Energy Harvester Engine.

Models contact-separation / sliding-mode electrostatic power harvesting from
wind-induced leaf flutter and raindrop impact across greenhouse canopies.
"""

from pydantic import BaseModel, Field


class CanopyTENGResult(BaseModel):
    """Telemetry output for a canopy TENG micro-harvester array."""

    wind_speed_m_s: float = Field(..., description="Canopy airflow velocity (m/s)")
    rain_intensity_mm_h: float = Field(..., description="Overhead misting / rain rate (mm/h)")
    active_leaf_patches: int = Field(..., description="Number of PTFE/Kapton leaf TENG patches")
    open_circuit_voltage_v: float = Field(..., description="Peak TENG output voltage (V)")
    harvested_power_mw: float = Field(..., description="Total rectified micro-power (mW)")
    battery_free_sustainable: bool = Field(..., description="True if harvested_power_mw >= 12.0 mW")
    status: str = Field(..., description="TENG harvesting verdict")


class CanopyTENGEngine:
    """Computes harvested micro-power from wind-flutter and mist-droplet TENGs."""

    def harvest_energy(
        self,
        wind_speed_m_s: float = 2.8,
        rain_intensity_mm_h: float = 4.0,
        active_leaf_patches: int = 24,
    ) -> CanopyTENGResult:
        """Simulates electrostatic charge harvesting across canopy TENG nodes."""
        open_circuit_v = round(min(240.0, wind_speed_m_s * 32.0 + rain_intensity_mm_h * 6.5), 1)
        per_patch_mw = min(2.5, (wind_speed_m_s ** 1.4) * 0.22 + rain_intensity_mm_h * 0.08)
        harvested_mw = round(per_patch_mw * max(1, active_leaf_patches), 2)
        sustainable = harvested_mw >= 12.0

        if wind_speed_m_s > 15.0:
            status = "HIGH_WIND_SHUNT_PROTECTION"
        elif sustainable:
            status = "TENG_SELF_POWERED_MESH_ACTIVE"
        else:
            status = "LOW_EXCITE_DUTY_CYCLE_SLEEP"

        return CanopyTENGResult(
            wind_speed_m_s=round(wind_speed_m_s, 2),
            rain_intensity_mm_h=round(rain_intensity_mm_h, 1),
            active_leaf_patches=active_leaf_patches,
            open_circuit_voltage_v=open_circuit_v,
            harvested_power_mw=harvested_mw,
            battery_free_sustainable=sustainable,
            status=status,
        )
