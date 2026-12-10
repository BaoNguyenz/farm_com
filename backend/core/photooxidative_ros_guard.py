"""
Photo-Oxidative Reactive Oxygen Species (ROS) & Antioxidant Guard Engine.

Fuses biophoton UPE flux and PAM Fv/Fm quantum yield to trigger automated
shade-screen deployment and foliar ascorbate/proline antioxidant dosing
before irreversible chlorosis occurs.
"""

from pydantic import BaseModel, Field


class ROSGuardResult(BaseModel):
    """Telemetry output for photo-oxidative ROS mitigation."""

    photon_flux_cps_cm2: float = Field(..., description="UPE biophoton flux (counts/s/cm2)")
    fv_fm_ratio: float = Field(..., description="PSII maximum quantum efficiency")
    ros_risk_score: float = Field(..., description="Composite ROS oxidative stress score (0-100)")
    shade_curtain_pct: float = Field(..., description="Recommended shade-screen closure (%)")
    foliar_ascorbate_dose_g_l: float = Field(..., description="Recommended antioxidant spray (g/L)")
    chloroplast_safe: bool = Field(..., description="True when ros_risk_score < 55.0")
    status: str = Field(..., description="ROS mitigation verdict")


class PhotooxidativeROSGuardEngine:
    """Fuses UPE biophoton & PAM PSII telemetry to guard chloroplasts against ROS."""

    def evaluate_ros_guard(
        self,
        photon_flux_cps_cm2: float = 68.0,
        fv_fm_ratio: float = 0.811,
    ) -> ROSGuardResult:
        """Computes composite ROS risk and mitigation actions."""
        upe_term = max(0.0, (photon_flux_cps_cm2 - 40.0) / 2.2)
        psii_term = max(0.0, (0.82 - fv_fm_ratio) * 280.0)
        ros_score = round(min(100.0, upe_term + psii_term), 1)
        chloroplast_safe = ros_score < 55.0

        if not chloroplast_safe:
            shade_pct = round(min(70.0, 25.0 + ros_score * 0.45), 1)
            ascorbate_g_l = round(min(2.5, 0.5 + (ros_score - 50.0) * 0.04), 2)
            status = "ROS_MITIGATION_SHADE_AND_ANTIOXIDANT"
        else:
            shade_pct = 0.0
            ascorbate_g_l = 0.0
            status = "CHLOROPLAST_ROS_HOMEOSTASIS"

        return ROSGuardResult(
            photon_flux_cps_cm2=round(photon_flux_cps_cm2, 1),
            fv_fm_ratio=round(fv_fm_ratio, 3),
            ros_risk_score=ros_score,
            shade_curtain_pct=shade_pct,
            foliar_ascorbate_dose_g_l=ascorbate_g_l,
            chloroplast_safe=chloroplast_safe,
            status=status,
        )
