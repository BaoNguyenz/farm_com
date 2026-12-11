"""
Lytic Bacteriophage Cocktail Biocontrol Engine (Ralstonia solanacearum Wilt).

Models Multiplicity of Infection (MOI), lytic burst kinetics, and selective
elimination of vascular wilt bacteria without harming beneficial rhizosphere
microbiota or leaving antibiotic residues.
"""

from pydantic import BaseModel, Field


class PhageLyticResult(BaseModel):
    """Telemetry output for lytic bacteriophage fertigation."""

    phage_titer_pfu_ml: float = Field(..., description="Applied phage cocktail titer (PFU/mL)")
    pathogen_load_cfu_ml: float = Field(..., description="Target Ralstonia load (CFU/mL)")
    moi_ratio: float = Field(..., description="Multiplicity of Infection (PFU / CFU)")
    wilt_bacteria_reduction_pct: float = Field(..., description="Target pathogen lysis (%)")
    beneficial_flora_spared_pct: float = Field(..., description="Non-target rhizosphere flora spared (%)")
    cocktail_effective: bool = Field(..., description="True when moi_ratio >= 10.0")
    status: str = Field(..., description="Phage biocontrol verdict")


class BacteriophageLyticEngine:
    """Computes lytic bacteriophage MOI and targeted pathogen clearance."""

    def dose_phage_cocktail(
        self,
        phage_titer_pfu_ml: float = 1.5e8,
        pathogen_load_cfu_ml: float = 5.0e6,
    ) -> PhageLyticResult:
        """Simulates targeted bacteriophage lysis of Ralstonia solanacearum."""
        moi = round(phage_titer_pfu_ml / max(1.0, pathogen_load_cfu_ml), 1)
        cocktail_effective = moi >= 10.0
        reduction = round(min(99.6, 55.0 + min(44.6, moi * 1.45)), 1)
        flora_spared = 99.4  # Host-specific tail-fiber binding spares beneficial microbes

        if cocktail_effective:
            status = "PHAGE_LYTIC_CLEARANCE_ANTIBIOTIC_FREE"
        elif moi >= 2.0:
            status = "SUB_OPTIMAL_MOI_BOOST_TITER"
        else:
            status = "LOW_MOI_PATHOGEN_OUTGROWTH_RISK"

        return PhageLyticResult(
            phage_titer_pfu_ml=phage_titer_pfu_ml,
            pathogen_load_cfu_ml=pathogen_load_cfu_ml,
            moi_ratio=moi,
            wilt_bacteria_reduction_pct=reduction,
            beneficial_flora_spared_pct=flora_spared,
            cocktail_effective=cocktail_effective,
            status=status,
        )
