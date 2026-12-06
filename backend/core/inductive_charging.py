"""
Resonant Inductive Wireless Charging Pad (85 kHz) & Coil Alignment Engine.

Models contactless power transfer for autonomous field rovers and UAV drones:
- Coupling factor k(dx, dz) degradation from lateral misalignment and air-gap distance.
- Resonant coil power transfer efficiency (85-92% aligned) and pad thermal safety.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pydantic import BaseModel


class InductiveChargeResult(BaseModel):
    """Wireless power transfer efficiency and thermal state."""
    lateral_misalignment_cm: float
    air_gap_cm: float
    coil_coupling_k: float
    transfer_efficiency_pct: float
    delivered_power_w: float
    pad_temp_c: float
    charge_status: str


@dataclass
class InductiveChargingEngine:
    """
    Simulates 85 kHz resonant inductive wireless charging for field robots & UAVs.
    """

    def evaluate_wireless_transfer(
        self,
        transmitter_power_w: float = 650.0,
        lateral_misalignment_cm: float = 1.5,
        air_gap_cm: float = 4.0,
        ambient_temp_c: float = 24.0,
    ) -> InductiveChargeResult:
        """
        Calculates magnetic coupling k, transfer efficiency, and pad coil temperature.
        """
        # Coupling degrades with radial offset and air gap
        k = max(0.05, 0.35 * math.exp(-0.08 * lateral_misalignment_cm) * math.exp(-0.07 * air_gap_cm))
        eff = min(0.93, max(0.35, 0.94 * (k / (k + 0.025))))
        delivered_w = transmitter_power_w * eff
        waste_w = transmitter_power_w - delivered_w
        pad_temp = ambient_temp_c + waste_w * 0.18

        if lateral_misalignment_cm > 8.0 or eff < 0.65:
            status = "REPOSITION_VEHICLE_COIL_MISALIGNED"
        elif pad_temp > 58.0:
            status = "THERMAL_DERATING_ACTIVE"
        else:
            status = "RESONANT_CHARGING_OPTIMAL"

        return InductiveChargeResult(
            lateral_misalignment_cm=lateral_misalignment_cm,
            air_gap_cm=air_gap_cm,
            coil_coupling_k=round(k, 3),
            transfer_efficiency_pct=round(eff * 100.0, 1),
            delivered_power_w=round(delivered_w, 1),
            pad_temp_c=round(pad_temp, 1),
            charge_status=status,
        )
