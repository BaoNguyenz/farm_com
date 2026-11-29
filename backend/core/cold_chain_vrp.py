"""
Cold-Chain Vehicle Routing (VRP) & Reefer Thermal Leakage Logistics Engine.

Models refrigerated transport dispatch from highland farms to urban/air-cargo hubs:
- Reefer box conductive/convective thermal leakage Q_leak = UA * (T_amb - T_cargo).
- Transit duration, fuel/electric reefer energy consumption, and cumulative Degree-Hours.
- Export Grade AAA arrival verification across multi-stop delivery routes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel, Field


class DeliveryStop(BaseModel):
    """Cold-chain logistics destination node."""
    stop_id: str
    distance_km: float = Field(..., gt=0.0)
    demand_kg: float = Field(..., gt=0.0)
    ambient_temp_c: float = Field(30.0)


class ColdChainRoutePlan(BaseModel):
    """Consolidated reefer dispatch plan and thermal compliance metrics."""
    total_distance_km: float
    total_cargo_kg: float
    estimated_transit_hours: float
    reefer_thermal_leakage_kwh: float
    reefer_compressor_energy_kwh: float
    peak_cargo_temp_c: float
    transit_degree_hours: float
    arrives_grade_aaa: bool
    route_status: str


@dataclass
class ColdChainVRPEngine:
    """
    Evaluates multi-stop reefer routing, thermal leakage, and Degree-Hour compliance.
    """
    REEFER_BOX_UA_W_K: ClassVar[float] = 42.0  # Insulated polyurethane reefer body
    AVG_SPEED_KM_H: ClassVar[float] = 52.0

    def evaluate_route(
        self,
        stops: list[DeliveryStop],
        setpoint_temp_c: float = 2.0,
        compressor_capacity_w: float = 3500.0,
        reefer_cop: float = 2.1,
    ) -> ColdChainRoutePlan:
        """
        Computes total route distance, transit time, thermal leakage, and Degree-Hours.
        """
        if not stops:
            return ColdChainRoutePlan(
                total_distance_km=0.0,
                total_cargo_kg=0.0,
                estimated_transit_hours=0.0,
                reefer_thermal_leakage_kwh=0.0,
                reefer_compressor_energy_kwh=0.0,
                peak_cargo_temp_c=setpoint_temp_c,
                transit_degree_hours=0.0,
                arrives_grade_aaa=True,
                route_status="NO_ACTIVE_DELIVERIES",
            )

        total_dist = sum(s.distance_km for s in stops)
        total_cargo = sum(s.demand_kg for s in stops)
        # Include 20 min (0.33h) unloading/door-opening per stop
        transit_h = (total_dist / self.AVG_SPEED_KM_H) + (len(stops) * 0.33)

        mean_amb = sum(s.ambient_temp_c for s in stops) / len(stops)
        # Door-opening penalty increases effective heat load by 15%
        q_leak_w = self.REEFER_BOX_UA_W_K * max(0.0, mean_amb - setpoint_temp_c) * 1.15
        leakage_kwh = (q_leak_w * transit_h) / 1000.0
        comp_kwh = leakage_kwh / max(1.0, reefer_cop)

        # If heat infiltration exceeds compressor capacity, cargo warms slightly
        overload_w = max(0.0, q_leak_w - compressor_capacity_w)
        temp_drift = (overload_w / 1000.0) * 1.8 + (0.4 * len(stops))
        peak_temp = round(setpoint_temp_c + temp_drift, 2)
        degree_hours = round(max(0.0, peak_temp - 1.5) * transit_h, 2)

        grade_aaa = degree_hours <= 30.0 and peak_temp <= 4.5
        status = "GRADE_AAA_COLD_CHAIN_INTACT" if grade_aaa else "WARNING_REEFER_THERMAL_DRIFT"

        return ColdChainRoutePlan(
            total_distance_km=round(total_dist, 1),
            total_cargo_kg=round(total_cargo, 1),
            estimated_transit_hours=round(transit_h, 2),
            reefer_thermal_leakage_kwh=round(leakage_kwh, 2),
            reefer_compressor_energy_kwh=round(comp_kwh, 2),
            peak_cargo_temp_c=peak_temp,
            transit_degree_hours=degree_hours,
            arrives_grade_aaa=grade_aaa,
            route_status=status,
        )
