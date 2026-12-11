"""
Quorum-Sensing (AHL Lactonase) Biofilm Disruption Engine.

Models enzymatic cleavage of N-acyl homoserine lactone (AHL) autoinducers
to silence bacterial virulence genes and disperse vascular biofilm without
applying bactericidal antibiotic selection pressure.
"""

from pydantic import BaseModel, Field


class QuorumBlockerResult(BaseModel):
    """Telemetry output for AHL quorum-quenching biocontrol."""

    ahl_lactonase_u_ml: float = Field(..., description="Applied AHL lactonase enzyme activity (U/mL)")
    initial_ahl_nm: float = Field(..., description="Rhizosphere AHL autoinducer concentration (nM)")
    residual_ahl_nm: float = Field(..., description="Post-cleavage AHL concentration (nM)")
    biofilm_disruption_pct: float = Field(..., description="Extracellular biofilm dispersal (%)")
    virulence_silenced: bool = Field(..., description="True when residual_ahl_nm <= 15.0 nM")
    status: str = Field(..., description="Quorum-quenching verdict")


class QuorumSensingBlockerEngine:
    """Computes AHL signal cleavage and biofilm dispersal."""

    def quench_quorum(
        self,
        ahl_lactonase_u_ml: float = 12.0,
        initial_ahl_nm: float = 140.0,
    ) -> QuorumBlockerResult:
        """Simulates enzymatic hydrolysis of bacterial AHL quorum signals."""
        cleavage_ratio = min(0.96, (ahl_lactonase_u_ml / 14.0) * 0.88)
        residual_ahl = round(initial_ahl_nm * (1.0 - cleavage_ratio), 1)
        biofilm_disruption = round(min(94.0, cleavage_ratio * 95.0), 1)
        virulence_silenced = residual_ahl <= 15.0

        if virulence_silenced:
            status = "QUORUM_SIGNAL_SILENCED_BIOFILM_DISPERSED"
        else:
            status = "RESIDUAL_AHL_BOOST_LACTONASE"

        return QuorumBlockerResult(
            ahl_lactonase_u_ml=round(ahl_lactonase_u_ml, 1),
            initial_ahl_nm=round(initial_ahl_nm, 1),
            residual_ahl_nm=residual_ahl,
            biofilm_disruption_pct=biofilm_disruption,
            virulence_silenced=virulence_silenced,
            status=status,
        )
