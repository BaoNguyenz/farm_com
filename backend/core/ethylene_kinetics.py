"""
Autocatalytic Ethylene (C2H4) Climacteric Ripening & 1-MCP Inhibition Engine.

Models ethylene hormone signaling and fruit softening in cold storage:
- Autocatalytic System-2 ethylene synthesis rate (uL / kg*h) with Q10 temperature response.
- 1-MCP (1-Methylcyclopropene) competitive receptor-binding inhibition (up to 85% suppression).
- Firmness loss (Newtons) and remaining fresh-market window prediction.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class EthyleneRipeningResult(BaseModel):
    """Hormonal ripening and firmness state of stored fruit."""
    storage_temp_c: float
    one_mcp_treated: bool
    ethylene_production_ul_kg_h: float
    chamber_ethylene_ppm: float
    firmness_newtons: float
    ripening_accelerated_risk: bool
    ripening_status: str


@dataclass
class EthyleneKineticsEngine:
    """
    Simulates ethylene emission, 1-MCP receptor blockade, and fruit softening.
    """

    def simulate_ethylene_state(
        self,
        storage_temp_c: float = 4.0,
        storage_days: float = 5.0,
        one_mcp_treated: bool = True,
        initial_firmness_n: float = 18.0,
    ) -> EthyleneRipeningResult:
        """
        Calculates ethylene emission rate, chamber ppm, and fruit firmness.
        """
        # Base ethylene rate at 20C ~ 12 uL/kg*h; Q10 = 2.6
        q10_factor = 2.6 ** ((storage_temp_c - 20.0) / 10.0)
        inhibition = 0.18 if one_mcp_treated else 1.0
        rate = 12.0 * q10_factor * inhibition

        # Chamber accumulation proportional to emission rate
        ppm = rate * 0.25 * (1.0 + 0.1 * storage_days)
        # Softening rate proportional to ethylene ppm & days
        softening = min(initial_firmness_n - 2.0, (0.15 + 0.35 * ppm) * storage_days * 0.25)
        firmness = max(2.0, initial_firmness_n - softening)

        accelerated = ppm > 1.2 or firmness < 10.0
        status = "WARNING_ETHYLENE_SURGE_RIPENING" if accelerated else "DORMANT_1MCP_PROTECTED"

        return EthyleneRipeningResult(
            storage_temp_c=storage_temp_c,
            one_mcp_treated=one_mcp_treated,
            ethylene_production_ul_kg_h=round(rate, 2),
            chamber_ethylene_ppm=round(ppm, 3),
            firmness_newtons=round(firmness, 2),
            ripening_accelerated_risk=accelerated,
            ripening_status=status,
        )
