"""
Botrytis cinerea Dew-Point Margin & Leaf Wetness Lockout Engine.

Models leaf-surface dew condensation risk from air temperature, relative
humidity, and Magnus dew-point margin to lock out gray mold spore germination
without synthetic fungicides.
"""

import math

from pydantic import BaseModel, Field


class BotrytisLockoutResult(BaseModel):
    """Telemetry output for Botrytis dew-point margin lockout."""

    air_temp_c: float = Field(..., description="Greenhouse air temperature (C)")
    relative_humidity_pct: float = Field(..., description="Greenhouse RH (%)")
    dew_point_c: float = Field(..., description="Magnus dew-point temperature (C)")
    dew_point_margin_c: float = Field(..., description="Air temp minus dew point (C)")
    botrytis_risk_index: float = Field(..., description="Spore germination risk score (0-100)")
    botrytis_locked_out: bool = Field(..., description="True when dew_point_margin_c >= 3.5 C")
    status: str = Field(..., description="Botrytis lockout verdict")


class BotrytisDewLockoutEngine:
    """Computes Magnus dew-point margin to prevent Botrytis leaf wetness."""

    def evaluate_lockout(
        self,
        air_temp_c: float = 18.0,
        relative_humidity_pct: float = 65.0,
    ) -> BotrytisLockoutResult:
        """Evaluates Botrytis gray-mold lockout via dew-point margin."""
        rh = min(99.9, max(5.0, relative_humidity_pct))
        a, b = 17.625, 243.04
        alpha = math.log(rh / 100.0) + (a * air_temp_c) / (b + air_temp_c)
        dew_point = round((b * alpha) / (a - alpha), 1)
        margin = round(air_temp_c - dew_point, 1)

        risk_idx = round(min(100.0, max(0.0, (95.0 - margin * 15.0))), 1)
        locked_out = margin >= 3.5

        if locked_out:
            status = "BOTRYTIS_DEW_LOCKED_OUT_SAFE"
        elif margin >= 1.5:
            status = "CONDENSATION_WARNING_BOOST_DESICCANT"
        else:
            status = "CRITICAL_LEAF_WETNESS_BOTRYTIS_RISK"

        return BotrytisLockoutResult(
            air_temp_c=round(air_temp_c, 1),
            relative_humidity_pct=round(rh, 1),
            dew_point_c=dew_point,
            dew_point_margin_c=margin,
            botrytis_risk_index=risk_idx,
            botrytis_locked_out=locked_out,
            status=status,
        )
