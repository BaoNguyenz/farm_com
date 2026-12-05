"""
Rhizosphere Ultra-Low-Power MPPT Harvester & Autonomous LoRaWAN Sensor Budget Engine.

Models energy harvesting from Plant-MFCs into supercapacitors to power off-grid IoT nodes:
- Boost converter efficiency (~78%) and supercapacitor daily energy accrual (J/day).
- LoRaWAN transmit/sleep duty-cycle energy balance for battery-free soil sensors.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class HarvesterBudgetResult(BaseModel):
    """Power autonomy of a Plant-MFC powered LoRaWAN IoT node."""
    mfc_input_power_mw: float
    harvested_energy_j_day: float
    lorawan_packets_per_day: int
    node_energy_demand_j_day: float
    autonomy_surplus_pct: float
    battery_free_sustainable: bool


@dataclass
class RhizosphereHarvesterEngine:
    """
    Computes boost-converter energy yield and LoRaWAN sensor duty-cycle balance.
    """

    def evaluate_sensor_autonomy(
        self,
        mfc_power_mw: float = 2200.0,
        boost_efficiency: float = 0.78,
        lorawan_packets_per_day: int = 96,
        energy_per_packet_j: float = 0.45,
        sleep_power_mw: float = 0.05,
    ) -> HarvesterBudgetResult:
        """
        Calculates daily harvested energy vs IoT node consumption.
        1 mW * 86.4 s = 0.0864 J -> 1 mW * 86400 s = 86.4 J/day.
        """
        harvested_j = mfc_power_mw * boost_efficiency * 86.4
        demand_j = (lorawan_packets_per_day * energy_per_packet_j) + (sleep_power_mw * 86.4)
        surplus_pct = ((harvested_j - demand_j) / max(0.1, demand_j)) * 100.0

        return HarvesterBudgetResult(
            mfc_input_power_mw=mfc_power_mw,
            harvested_energy_j_day=round(harvested_j, 1),
            lorawan_packets_per_day=lorawan_packets_per_day,
            node_energy_demand_j_day=round(demand_j, 1),
            autonomy_surplus_pct=round(surplus_pct, 1),
            battery_free_sustainable=harvested_j >= demand_j,
        )
