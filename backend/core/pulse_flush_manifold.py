"""
Hydraulic Pulse-Flush Drip Manifold & Christiansen Uniformity (CU) Engine.

Models automated end-cap pulse flushing (> 0.6 m/s scouring velocity) to
evacuate detached biofilm and restore emitter Christiansen Uniformity >= 94%.
"""

from pydantic import BaseModel, Field


class PulseFlushResult(BaseModel):
    """Telemetry output for drip lateral pulse-flush scouring."""

    scour_velocity_m_s: float = Field(..., description="Lateral flush scouring velocity (m/s)")
    flush_pulses_count: int = Field(..., description="Number of pressure-pulse cycles")
    christiansen_uniformity_pct: float = Field(..., description="Restored emitter CU (%)")
    flush_water_volume_l: float = Field(..., description="Flush water volume used (L)")
    uniformity_restored: bool = Field(..., description="True when christiansen_uniformity_pct >= 92.0%")
    status: str = Field(..., description="Pulse-flush manifold verdict")


class PulseFlushManifoldEngine:
    """Computes scouring velocity and emitter uniformity restoration."""

    def flush_laterals(
        self,
        scour_velocity_m_s: float = 0.85,
        flush_pulses_count: int = 6,
    ) -> PulseFlushResult:
        """Simulates automated hydraulic pulse-flushing of drip laterals."""
        if scour_velocity_m_s < 0.45:
            cu_pct = round(74.0 + scour_velocity_m_s * 20.0, 1)
            status = "LOW_SCOUR_VELOCITY_DEPOSIT_RISK"
        else:
            cu_pct = round(min(98.5, 84.0 + scour_velocity_m_s * 10.5 + flush_pulses_count * 0.7), 1)
            status = "DRIP_UNIFORMITY_RESTORED"

        flush_l = round(scour_velocity_m_s * flush_pulses_count * 4.5, 1)
        uniformity_restored = cu_pct >= 92.0

        return PulseFlushResult(
            scour_velocity_m_s=round(scour_velocity_m_s, 2),
            flush_pulses_count=flush_pulses_count,
            christiansen_uniformity_pct=cu_pct,
            flush_water_volume_l=flush_l,
            uniformity_restored=uniformity_restored,
            status=status,
        )
