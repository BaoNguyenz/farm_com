"""
Root-Hair Aerosol Absorption & Oxygenation Engine.

Models 3-8 um fog droplet deposition on fine root hairs, rhizosphere
O2 gas-exchange rate, and ion-uptake efficiency without root hypoxia.
"""

from pydantic import BaseModel, Field


class RootHairAbsorptionResult(BaseModel):
    """Telemetry output for fogponic root-hair absorption."""

    droplet_diameter_um: float = Field(..., description="Suspended fog droplet diameter (um)")
    fog_density_g_m3: float = Field(..., description="Chamber fog density (g/m3)")
    root_oxygenation_pct: float = Field(..., description="Root-zone atmospheric O2 saturation (%)")
    ion_uptake_efficiency_pct: float = Field(..., description="Active root-hair ion uptake (%)")
    root_hair_thriving: bool = Field(..., description="True when ion_uptake_efficiency_pct >= 80%")
    status: str = Field(..., description="Root-hair uptake verdict")


class RootHairAbsorptionEngine:
    """Computes aerosol nutrient absorption across suspended root hairs."""

    def absorb_mist(
        self,
        droplet_diameter_um: float = 4.18,
        fog_density_g_m3: float = 20.2,
    ) -> RootHairAbsorptionResult:
        """Evaluates root-hair oxygenation and aerosol nutrient uptake."""
        size_factor = 1.0 if droplet_diameter_um <= 8.0 else max(0.35, 8.0 / droplet_diameter_um)
        density_factor = min(1.0, fog_density_g_m3 / 18.0)
        uptake_eff = round(min(97.5, 91.0 * size_factor * density_factor), 1)
        root_o2 = round(min(99.5, 92.0 + (1.0 - density_factor * 0.1) * 7.0), 1)
        thriving = uptake_eff >= 80.0

        status = "ROOT_HAIR_AEROSOL_UPTAKE_OPTIMAL" if thriving else "LOW_FOG_UPTAKE_ADJUST_MIST"

        return RootHairAbsorptionResult(
            droplet_diameter_um=round(droplet_diameter_um, 2),
            fog_density_g_m3=round(fog_density_g_m3, 1),
            root_oxygenation_pct=root_o2,
            ion_uptake_efficiency_pct=uptake_eff,
            root_hair_thriving=thriving,
            status=status,
        )
