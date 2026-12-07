"""
Root-Zone Hypoxia Rescue & Pythium Suppression Engine.

Models rhizosphere dissolved oxygen recovery, aerobic root respiration ATP
yield, and anaerobic root-rot (Pythium / Phytophthora) suppression via
nanobubble oxygenation.
"""

from pydantic import BaseModel, Field


class RootHypoxiaResult(BaseModel):
    """Telemetry output for root-zone hypoxia recovery."""

    baseline_root_do_mg_l: float = Field(..., description="Initial root-zone DO (mg/L)")
    irrigated_do_mg_l: float = Field(..., description="Inflow nanobubble DO (mg/L)")
    recovered_root_do_mg_l: float = Field(..., description="Post-irrigation rhizosphere DO (mg/L)")
    pythium_suppression_pct: float = Field(..., description="Anaerobic oomycete suppression (%)")
    root_respiration_gain_pct: float = Field(..., description="Aerobic root ATP respiration gain (%)")
    hypoxia_resolved: bool = Field(..., description="True when recovered_root_do_mg_l >= 6.0 mg/L")
    status: str = Field(..., description="Root oxygenation verdict")


class RootHypoxiaRescueEngine:
    """Evaluates rhizosphere oxygen recovery and root-rot suppression."""

    def rescue_root_zone(
        self,
        baseline_root_do_mg_l: float = 2.8,
        irrigated_do_mg_l: float = 28.0,
        substrate_porosity: float = 0.58,
    ) -> RootHypoxiaResult:
        """Computes post-irrigation root DO recovery and Pythium suppression."""
        transfer_eff = min(0.75, 0.25 + substrate_porosity * 0.55)
        recovered_do = round(min(22.0, baseline_root_do_mg_l + (irrigated_do_mg_l - baseline_root_do_mg_l) * transfer_eff), 2)
        pythium_suppression = round(min(96.0, max(0.0, (recovered_do - 4.0) * 6.5)), 1)
        respiration_gain = round(min(45.0, max(0.0, (recovered_do - baseline_root_do_mg_l) * 3.1)), 1)
        hypoxia_resolved = recovered_do >= 6.0

        if not hypoxia_resolved:
            status = "CRITICAL_ROOT_HYPOXIA_PERSISTS"
        elif pythium_suppression >= 75.0:
            status = "ROOT_HYPOXIA_RESCUED_PYTHIUM_BLOCKED"
        else:
            status = "AEROBIC_RHIZOSPHERE_RESTORED"

        return RootHypoxiaResult(
            baseline_root_do_mg_l=round(baseline_root_do_mg_l, 2),
            irrigated_do_mg_l=round(irrigated_do_mg_l, 2),
            recovered_root_do_mg_l=recovered_do,
            pythium_suppression_pct=pythium_suppression,
            root_respiration_gain_pct=respiration_gain,
            hypoxia_resolved=hypoxia_resolved,
            status=status,
        )
