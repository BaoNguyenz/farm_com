"""
Soil Matric Potential Tensiometer & Air-Entry Cavitation Guard Engine.

Models porous ceramic-cup tensiometer suction (-10 to -85 kPa) to keep
high-value berry root zones in the readily-available water window (-12 to -30 kPa)
without saturation or tensiometer cavitation.
"""

from pydantic import BaseModel, Field


class MatricPotentialResult(BaseModel):
    """Telemetry output for soil matric potential tensiometer."""

    matric_suction_kpa: float = Field(..., description="Measured soil matric tension (kPa, negative)")
    target_min_kpa: float = Field(..., description="Lower readily-available threshold (kPa)")
    target_max_kpa: float = Field(..., description="Upper saturation threshold (kPa)")
    cavitation_risk: bool = Field(..., description="True when matric_suction_kpa < -80.0 kPa")
    tension_optimal: bool = Field(..., description="True when -35.0 <= matric_suction_kpa <= -10.0")
    status: str = Field(..., description="Matric potential verdict")


class MatricPotentialTensiometerEngine:
    """Evaluates root-zone matric suction and ceramic-cup cavitation risk."""

    def read_tensiometer(
        self,
        matric_suction_kpa: float = -18.5,
    ) -> MatricPotentialResult:
        """Evaluates soil matric potential against crop readily-available water band."""
        cavitation_risk = matric_suction_kpa < -80.0
        tension_optimal = -35.0 <= matric_suction_kpa <= -10.0

        if cavitation_risk:
            status = "TENSIOMETER_CAVITATION_REFILL_CUP"
        elif matric_suction_kpa > -10.0:
            status = "WATERLOGGED_ROOT_ZONE_LOWER_TROUGH"
        elif tension_optimal:
            status = "OPTIMAL_MATRIC_TENSION_WINDOW"
        else:
            status = "DRY_SOIL_TENSION_INCREASE_WICK"

        return MatricPotentialResult(
            matric_suction_kpa=round(matric_suction_kpa, 1),
            target_min_kpa=-35.0,
            target_max_kpa=-10.0,
            cavitation_risk=cavitation_risk,
            tension_optimal=tension_optimal,
            status=status,
        )
