"""
Atmospheric Fog Harvesting Mesh (Raschel Polypropylene) Aerodynamic Engine.

Models Dalat highland morning mist collection using vertical fog-catcher nets:
- Stokes number impaction efficiency on mesh filaments.
- Aerodynamic shade-coefficient & drainage efficiency.
- Daily potable/irrigation water yield (L/m^2/day) from Liquid Water Content (LWC).
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class FogHarvestResult(BaseModel):
    """Water yield and aerodynamic efficiency of a fog-harvesting array."""
    mesh_area_m2: float
    wind_speed_m_s: float
    fog_lwc_g_m3: float
    collection_efficiency_pct: float
    water_harvested_liters: float
    yield_l_per_m2: float
    fog_status: str


@dataclass
class FogHarvestingEngine:
    """
    Simulates Raschel mesh fog droplet impaction and water collection.
    """

    def simulate_fog_collection(
        self,
        mesh_area_m2: float = 40.0,
        wind_speed_m_s: float = 3.2,
        fog_lwc_g_m3: float = 0.45,
        fog_duration_hours: float = 4.5,
        shade_coeff: float = 0.50,
    ) -> FogHarvestResult:
        """
        Calculates fog water yield:
        V = A * LWC * u * eta_coll * 3.6 * hours (in Liters, since 1 g/m3 * m3 = g = 0.001 L).
        """
        # Impaction + aerodynamic + drainage efficiency (~22-35% for Raschel mesh)
        eta_aero = 4.0 * shade_coeff * (1.0 - shade_coeff) * 0.65
        eta_impaction = min(0.85, 0.35 + 0.12 * wind_speed_m_s)
        eta_drainage = 0.78
        eta_total = eta_aero * eta_impaction * eta_drainage

        # Mass flux g/s = A * u * LWC (g/m3) * eta_total -> Liters = g_s * 3600 * hours / 1000
        liters = (mesh_area_m2 * wind_speed_m_s * fog_lwc_g_m3 * eta_total) * (fog_duration_hours * 3.6)
        yield_per_m2 = liters / max(1.0, mesh_area_m2)
        status = "HIGH_FOG_HARVEST_ACTIVE" if liters >= 50.0 else "LOW_MIST_MONITORING"

        return FogHarvestResult(
            mesh_area_m2=mesh_area_m2,
            wind_speed_m_s=wind_speed_m_s,
            fog_lwc_g_m3=fog_lwc_g_m3,
            collection_efficiency_pct=round(eta_total * 100.0, 1),
            water_harvested_liters=round(liters, 1),
            yield_l_per_m2=round(yield_per_m2, 2),
            fog_status=status,
        )
