"""
LVDT Stem-Diameter Dendrometer & Maximum Daily Shrinkage (MDS) Engine.

Models micrometer-resolution diurnal stem diameter oscillation (dawn maximum
minus afternoon minimum) to detect plant water deficit and compute daily
stem radial growth rate.
"""

from pydantic import BaseModel, Field


class StemDendrometerResult(BaseModel):
    """Telemetry output for LVDT stem-diameter dendrometer."""

    dawn_max_diameter_um: float = Field(..., description="Dawn maximum stem diameter (um)")
    afternoon_min_diameter_um: float = Field(..., description="Midday minimum stem diameter (um)")
    prev_dawn_diameter_um: float = Field(..., description="Previous day dawn diameter (um)")
    max_daily_shrinkage_um: float = Field(..., description="Maximum Daily Shrinkage MDS (um)")
    daily_stem_growth_um: float = Field(..., description="Net 24h stem radial growth (um)")
    water_deficit_stress: bool = Field(..., description="True when max_daily_shrinkage_um >= 180.0 um")
    status: str = Field(..., description="Dendrometer water-stress verdict")


class StemDendrometerLVDTEnigne:
    """Evaluates diurnal stem shrinkage (MDS) and net stem growth."""

    def analyze_stem_shrinkage(
        self,
        dawn_max_diameter_um: float = 12_480.0,
        afternoon_min_diameter_um: float = 12_395.0,
        prev_dawn_diameter_um: float = 12_435.0,
    ) -> StemDendrometerResult:
        """Computes MDS and 24h stem growth from LVDT micrometer readings."""
        mds = round(max(0.0, dawn_max_diameter_um - afternoon_min_diameter_um), 1)
        growth = round(dawn_max_diameter_um - prev_dawn_diameter_um, 1)
        water_stress = mds >= 180.0

        if water_stress:
            status = "HIGH_MDS_STEM_WATER_STRESS_IRRIGATE"
        elif growth < 0.0:
            status = "NEGATIVE_STEM_GROWTH_CHECK_TURGOR"
        else:
            status = "STEM_TURGOR_GROWTH_OPTIMAL"

        return StemDendrometerResult(
            dawn_max_diameter_um=round(dawn_max_diameter_um, 1),
            afternoon_min_diameter_um=round(afternoon_min_diameter_um, 1),
            prev_dawn_diameter_um=round(prev_dawn_diameter_um, 1),
            max_daily_shrinkage_um=mds,
            daily_stem_growth_um=growth,
            water_deficit_stress=water_stress,
            status=status,
        )
