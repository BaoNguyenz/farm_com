"""
Phosphorus-Carbon Mycorrhizal Biological Barter Engine.

Models biological market exchange between host plant photosynthate carbon
allocation and arbuscular mycorrhizal fungal (AMF) phosphorus delivery,
ensuring synthetic P does not suppress symbiotic colonization.
"""

from pydantic import BaseModel, Field


class MycorrhizalBarterResult(BaseModel):
    """Telemetry output for host-AMF phosphorus-carbon exchange."""

    soil_available_p_ppm: float = Field(..., description="Available soil orthophosphate (ppm)")
    plant_carbon_export_g_day: float = Field(..., description="Host sucrose/lipid C exported to AMF (g/day)")
    amf_phosphorus_delivered_mg_day: float = Field(..., description="AMF-delivered phosphorus (mg/day)")
    synthetic_p_reduction_pct: float = Field(..., description="Synthetic phosphate fertilizer offset (%)")
    symbiosis_active: bool = Field(..., description="True when soil_available_p_ppm <= 45 ppm")
    status: str = Field(..., description="Mycorrhizal barter verdict")


class PhosphorusMycorrhizalBarterEngine:
    """Computes optimal soil P window for active mycorrhizal nutrient barter."""

    def evaluate_barter(
        self,
        soil_available_p_ppm: float = 22.0,
        plant_carbon_export_g_day: float = 1.8,
    ) -> MycorrhizalBarterResult:
        """Evaluates host-AMF P-for-C exchange rate."""
        symbiosis_active = soil_available_p_ppm <= 45.0
        if not symbiosis_active:
            p_delivered = round(max(1.0, plant_carbon_export_g_day * 3.0), 1)
            p_offset = 10.0
            status = "HIGH_SOIL_P_SUPPRESSES_AMF_CUT_FERTILIZER"
        else:
            p_delivered = round(plant_carbon_export_g_day * 24.5, 1)
            p_offset = round(min(65.0, (p_delivered / 45.0) * 52.0), 1)
            status = "OPTIMAL_MYCORRHIZAL_P_BARTER"

        return MycorrhizalBarterResult(
            soil_available_p_ppm=round(soil_available_p_ppm, 1),
            plant_carbon_export_g_day=round(plant_carbon_export_g_day, 2),
            amf_phosphorus_delivered_mg_day=p_delivered,
            synthetic_p_reduction_pct=p_offset,
            symbiosis_active=symbiosis_active,
            status=status,
        )
