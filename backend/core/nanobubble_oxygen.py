"""
Ultrafine Oxygen Nanobubble Irrigation Generator Engine.

Models hydrodynamic cavitation / porous membrane oxygen nanobubble (< 200 nm)
supersaturation, zeta potential stability, and dissolved oxygen (DO) persistence
in fertigation lines.
"""

from pydantic import BaseModel, Field


class NanobubbleOxygenResult(BaseModel):
    """Telemetry output for ultrafine O2 nanobubble fertigation."""

    oxygen_flow_l_min: float = Field(..., description="Pure O2 feed rate (L/min)")
    water_flow_l_min: float = Field(..., description="Irrigation flow rate (L/min)")
    bubble_diameter_nm: float = Field(..., description="Mean nanobubble diameter (nm)")
    dissolved_oxygen_mg_l: float = Field(..., description="Supersaturated DO concentration (mg/L)")
    zeta_potential_mv: float = Field(..., description="Surface charge stability (mV)")
    supersaturation_ratio: float = Field(..., description="DO ratio vs 8.5 mg/L atmospheric saturation")
    nanobubble_stable: bool = Field(..., description="True if diameter <= 200 nm and |zeta| >= 25 mV")
    status: str = Field(..., description="Nanobubble generator verdict")


class NanobubbleOxygenEngine:
    """Computes nanobubble size, zeta potential, and DO supersaturation."""

    def generate_nanobubbles(
        self,
        oxygen_flow_l_min: float = 2.4,
        water_flow_l_min: float = 40.0,
        pump_pressure_bar: float = 4.2,
    ) -> NanobubbleOxygenResult:
        """Simulates O2 nanobubble injection into irrigation manifold."""
        flow = max(5.0, water_flow_l_min)
        gas_liquid_ratio = oxygen_flow_l_min / flow

        # Higher pressure & controlled gas/liquid ratio yield finer bubbles
        bubble_diameter_nm = round(max(65.0, min(320.0, 195.0 - pump_pressure_bar * 18.0 + gas_liquid_ratio * 450.0)), 1)
        dissolved_oxygen_mg_l = round(min(38.0, 8.5 + gas_liquid_ratio * 340.0 * (pump_pressure_bar / 4.0)), 2)
        zeta_potential_mv = round(-min(48.0, 22.0 + pump_pressure_bar * 3.8), 1)
        supersaturation_ratio = round(dissolved_oxygen_mg_l / 8.5, 2)

        nanobubble_stable = bubble_diameter_nm <= 200.0 and abs(zeta_potential_mv) >= 25.0
        if not nanobubble_stable:
            status = "COALESCENCE_RISK_INCREASE_PRESSURE"
        elif dissolved_oxygen_mg_l >= 22.0:
            status = "NANOBUBBLE_SUPERSATURATED_OPTIMAL"
        else:
            status = "NANOBUBBLE_MODERATE_DO"

        return NanobubbleOxygenResult(
            oxygen_flow_l_min=round(oxygen_flow_l_min, 2),
            water_flow_l_min=round(flow, 1),
            bubble_diameter_nm=bubble_diameter_nm,
            dissolved_oxygen_mg_l=dissolved_oxygen_mg_l,
            zeta_potential_mv=zeta_potential_mv,
            supersaturation_ratio=supersaturation_ratio,
            nanobubble_stable=nanobubble_stable,
            status=status,
        )
