"""
Unit tests for Cryogenic Germplasm Seed Vault Engine.
"""

from backend.core.cryo_seed_vault import CryoSeedVaultEngine


def test_cryo_vault_nominal_vitrified():
    """-192.4C and 78% LN2 level keeps germplasm vitrified with > 50 days autonomy."""
    engine = CryoSeedVaultEngine()
    res = engine.inspect_dewar(chamber_temp_c=-192.4, ln2_level_pct=78.0, boil_off_rate_l_day=1.6)
    assert res.vitrification_stable is True
    assert res.autonomy_days >= 50.0
    assert res.status == "CRYO_GERMPLASM_VITRIFIED_SAFE"


def test_cryo_vault_warming_alarm():
    """Chamber temp > -150C or LN2 < 25% triggers cryo warming alarm."""
    engine = CryoSeedVaultEngine()
    res = engine.inspect_dewar(chamber_temp_c=-135.0, ln2_level_pct=18.0)
    assert res.vitrification_stable is False
    assert res.status == "CRYO_WARMING_ALARM_REFILL_LN2"
