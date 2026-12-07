"""
Supercapacitor-Buffered Self-Powered LoRaWAN Sensor Node Engine.

Models TENG-rectified energy storage in a 1.5 F supercapacitor, LoRaWAN
telemetry packet TX budget, and zero-battery wireless canopy uptime.
"""

from pydantic import BaseModel, Field


class SupercapNodeResult(BaseModel):
    """Telemetry output for a battery-free supercapacitor sensor node."""

    capacitance_f: float = Field(..., description="Supercapacitor capacitance (F)")
    voltage_v: float = Field(..., description="Stored supercapacitor voltage (V)")
    stored_energy_j: float = Field(..., description="Available energy 0.5*C*V^2 (J)")
    tx_packets_supported: int = Field(..., description="Number of LoRaWAN packets buffered")
    duty_cycle_min: float = Field(..., description="Recommended telemetry interval (min)")
    mesh_online: bool = Field(..., description="True if voltage_v >= 2.2 V")
    status: str = Field(..., description="Node power-management verdict")


class SupercapSensorNodeEngine:
    """Manages supercapacitor charge budget for battery-free LoRaWAN canopy nodes."""

    def __init__(self, packet_energy_j: float = 0.085) -> None:
        self.packet_energy_j = packet_energy_j

    def evaluate_node_budget(
        self,
        harvested_power_mw: float = 29.9,
        capacitance_f: float = 1.5,
        charge_hours: float = 0.5,
    ) -> SupercapNodeResult:
        """Computes supercapacitor voltage and LoRaWAN TX packet capacity."""
        # Rectified charge efficiency ~72%
        energy_j = min(0.5 * capacitance_f * (3.3 ** 2), (harvested_power_mw / 1000.0) * 3600.0 * charge_hours * 0.72)
        voltage_v = round(min(3.3, ((2.0 * energy_j) / max(0.1, capacitance_f)) ** 0.5), 2)
        tx_packets = int(energy_j / self.packet_energy_j)
        mesh_online = voltage_v >= 2.2

        if not mesh_online:
            duty_cycle_min = 30.0
            status = "BROWN_OUT_DEEP_SLEEP_CHARGING"
        elif voltage_v >= 2.9:
            duty_cycle_min = 2.0
            status = "FULL_RATE_LORAWAN_MESH_ONLINE"
        else:
            duty_cycle_min = 5.0
            status = "NOMINAL_DUTY_CYCLE_ONLINE"

        return SupercapNodeResult(
            capacitance_f=round(capacitance_f, 2),
            voltage_v=voltage_v,
            stored_energy_j=round(energy_j, 2),
            tx_packets_supported=tx_packets,
            duty_cycle_min=duty_cycle_min,
            mesh_online=mesh_online,
            status=status,
        )
