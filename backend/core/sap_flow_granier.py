"""
Granier Thermal Dissipation Sap Flow & Whole-Plant Transpiration Engine.

Models xylem sap flux density using Granier's empirical thermal dissipation equation:
- Dimensionless flow index K = (DeltaT_max - DeltaT) / DeltaT.
- Sap flux density J_s = 119 * K^1.231 (g / m^2*s) -> whole-plant transpiration (L/day).
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class SapFlowResult(BaseModel):
    """Real-time xylem sap flux and whole-plant transpiration telemetry."""
    delta_t_max_c: float
    delta_t_measured_c: float
    granier_index_k: float
    sap_flux_density_g_m2_s: float
    plant_transpiration_l_day: float
    stomatal_closure_stress: bool


@dataclass
class SapFlowGranierEngine:
    """
    Computes xylem sap flux density J_s from Granier thermal dissipation probes.
    """

    def compute_sap_flow(
        self,
        delta_t_max_c: float = 12.5,
        delta_t_measured_c: float = 7.2,
        sapwood_area_cm2: float = 18.0,
        daylight_hours: float = 11.0,
    ) -> SapFlowResult:
        """
        Granier (1985): K = (dT_max - dT) / dT, J_s = 119 * K^1.231 (g/m^2/s).
        """
        dt = max(0.5, min(delta_t_max_c, delta_t_measured_c))
        k_val = max(0.0, (delta_t_max_c - dt) / dt)
        j_s = 119.0 * (k_val ** 1.231)

        # Sapwood area in m^2 = cm^2 * 1e-4; mass/day in L = J_s * A_m2 * hours * 3600 / 1000
        transp_l = j_s * (sapwood_area_cm2 * 1e-4) * (daylight_hours * 3.6)
        stress = k_val < 0.15

        return SapFlowResult(
            delta_t_max_c=delta_t_max_c,
            delta_t_measured_c=delta_t_measured_c,
            granier_index_k=round(k_val, 3),
            sap_flux_density_g_m2_s=round(j_s, 1),
            plant_transpiration_l_day=round(transp_l, 2),
            stomatal_closure_stress=stress,
        )
