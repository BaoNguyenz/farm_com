"""
Hydraulic Surge & Water-Hammer Pressure Spike Guard Engine.

Models Joukowsky pressure surge (dP = rho * c * dv) during valve closure
in pressurized HDPE irrigation mains, coordinating soft-close actuators and
bladder surge arrestors to prevent pipe burst.
"""

from pydantic import BaseModel, Field


class SurgeGuardResult(BaseModel):
    """Telemetry output for water-hammer surge protection."""

    flow_velocity_m_s: float = Field(..., description="Pre-closure pipe velocity (m/s)")
    valve_closure_sec: float = Field(..., description="Actuator closing ramp duration (s)")
    surge_pressure_bar: float = Field(..., description="Peak Joukowsky surge overpressure (bar)")
    total_peak_pressure_bar: float = Field(..., description="Static + surge peak pressure (bar)")
    pipe_burst_safe: bool = Field(..., description="True when total_peak_pressure_bar <= 10.0 bar")
    status: str = Field(..., description="Hydraulic surge verdict")


class SurgeWaterHammerGuardEngine:
    """Evaluates Joukowsky water-hammer spikes and soft-close valve safety."""

    def assess_surge(
        self,
        flow_velocity_m_s: float = 1.9,
        valve_closure_sec: float = 4.5,
        static_pressure_bar: float = 3.2,
    ) -> SurgeGuardResult:
        """Computes damped Joukowsky surge pressure for HDPE irrigation lines."""
        # Wave speed in HDPE ~380 m/s; slow closure (> 2.5s) attenuates spike
        attenuation = min(1.0, 1.5 / max(0.3, valve_closure_sec))
        joukowsky_bar = (1000.0 * 380.0 * flow_velocity_m_s) / 100_000.0
        surge_bar = round(joukowsky_bar * attenuation, 2)
        total_peak_bar = round(static_pressure_bar + surge_bar, 2)
        pipe_safe = total_peak_bar <= 10.0

        if not pipe_safe:
            status = "WATER_HAMMER_BURST_RISK_SLOW_VALVE"
        elif surge_bar <= 2.5:
            status = "SURGE_DAMPED_HDPE_SAFE"
        else:
            status = "MODERATE_SURGE_MONITOR_ARRESTOR"

        return SurgeGuardResult(
            flow_velocity_m_s=round(flow_velocity_m_s, 2),
            valve_closure_sec=round(valve_closure_sec, 2),
            surge_pressure_bar=surge_bar,
            total_peak_pressure_bar=total_peak_bar,
            pipe_burst_safe=pipe_safe,
            status=status,
        )
