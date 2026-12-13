"""
In-Pipe Micro-Hydro Vortex Turbine Energy Recovery Engine.

Models hydraulic energy recovery (P = rho * g * Q * H * eta) from excess
elevation head in gravity-fed highland irrigation mains, replacing passive
pressure-reducing valves with clean electricity generation.
"""

from pydantic import BaseModel, Field


class InPipeHydroResult(BaseModel):
    """Telemetry output for in-pipe micro-hydro turbine."""

    flow_rate_l_s: float = Field(..., description="Pipe volumetric flow rate (L/s)")
    net_head_m: float = Field(..., description="Excess hydraulic head across turbine (m)")
    turbine_efficiency_pct: float = Field(..., description="Vortex/Pelton runner efficiency (%)")
    recovered_power_w: float = Field(..., description="Generated electrical power (W)")
    daily_energy_kwh: float = Field(..., description="Daily recovered energy (kWh/day)")
    downstream_pressure_ok: bool = Field(..., description="True when residual head >= 12.0 m")
    status: str = Field(..., description="Micro-hydro operational verdict")


class InPipeMicroHydroEngine:
    """Computes hydraulic power recovery in gravity-fed irrigation pipelines."""

    def recover_pipe_energy(
        self,
        flow_rate_l_s: float = 8.5,
        total_head_m: float = 48.0,
        required_downstream_head_m: float = 18.0,
        turbine_efficiency_pct: float = 72.0,
    ) -> InPipeHydroResult:
        """Simulates in-pipe micro-hydro power generation from excess head."""
        net_head = round(max(0.0, total_head_m - required_downstream_head_m), 1)
        downstream_ok = required_downstream_head_m >= 12.0
        # P (W) = 9810 * Q(m3/s) * H(m) * eta
        q_m3_s = flow_rate_l_s / 1000.0
        power_w = round(9810.0 * q_m3_s * net_head * (turbine_efficiency_pct / 100.0), 1)
        daily_kwh = round((power_w * 10.0) / 1000.0, 2)  # 10h irrigation window

        if not downstream_ok:
            status = "LOW_DOWNSTREAM_PRESSURE_BYPASS"
        elif power_w >= 800.0:
            status = "MICRO_HYDRO_RECOVERY_OPTIMAL"
        else:
            status = "LOW_HEAD_TRICKLE_GENERATION"

        return InPipeHydroResult(
            flow_rate_l_s=round(flow_rate_l_s, 2),
            net_head_m=net_head,
            turbine_efficiency_pct=round(turbine_efficiency_pct, 1),
            recovered_power_w=power_w,
            daily_energy_kwh=daily_kwh,
            downstream_pressure_ok=downstream_ok,
            status=status,
        )
