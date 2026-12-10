"""
Hailstone Kinetic Impact Detection & Greenhouse Roof Shielding Engine.

Models acoustic-piezoelectric hailstone diameter estimation, impact kinetic
energy (J), and automated retractable polycarbonate/mesh hail-shield deployment.
"""

from pydantic import BaseModel, Field


class HailShieldResult(BaseModel):
    """Telemetry output for hail impact detection and roof protection."""

    hail_diameter_mm: float = Field(..., description="Estimated hailstone diameter (mm)")
    impact_energy_j: float = Field(..., description="Single hailstone impact kinetic energy (J)")
    impacts_per_m2_min: int = Field(..., description="Detected impacts per m2 per minute")
    shield_deployed: bool = Field(..., description="True when hail_diameter_mm >= 12.0 mm")
    glazing_intact: bool = Field(..., description="True if impact_energy_j <= 18.0 J or shield deployed")
    status: str = Field(..., description="Hail protection verdict")


class HailKineticShieldEngine:
    """Computes hail kinetic energy and triggers automated roof hail-net deployment."""

    def assess_hail_impact(
        self,
        hail_diameter_mm: float = 8.0,
        impacts_per_m2_min: int = 15,
        shield_armed: bool = True,
    ) -> HailShieldResult:
        """Evaluates hailstone kinetic energy and glazing safety."""
        # Approximate spherical ice mass * 0.5 * v_terminal^2
        impact_energy_j = round(0.00045 * (hail_diameter_mm ** 3.1), 2)
        shield_deployed = hail_diameter_mm >= 12.0 and shield_armed
        glazing_intact = impact_energy_j <= 18.0 or shield_deployed

        if not glazing_intact:
            status = "CRITICAL_HAIL_GLAZING_FRACTURE_RISK"
        elif shield_deployed:
            status = "HAIL_SHIELD_DEPLOYED_GLAZING_PROTECTED"
        else:
            status = "NO_HAIL_THREAT_CLEAR"

        return HailShieldResult(
            hail_diameter_mm=round(hail_diameter_mm, 1),
            impact_energy_j=impact_energy_j,
            impacts_per_m2_min=impacts_per_m2_min,
            shield_deployed=shield_deployed,
            glazing_intact=glazing_intact,
            status=status,
        )
