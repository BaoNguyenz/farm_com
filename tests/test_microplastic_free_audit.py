"""
Unit tests for Soil Microplastic-Free Audit Engine.
"""

from backend.core.microplastic_free_audit import MicroplasticFreeAuditEngine


def test_microplastic_free_certified():
    """4.5 ha PHA bio-mulch avoids 1,980 kg/yr LDPE and certifies soil."""
    engine = MicroplasticFreeAuditEngine()
    res = engine.audit_soil_plastic(cultivated_ha=4.5, soil_microplastic_particles_kg=1.2)
    assert res.microplastic_free_certified is True
    assert res.ldpe_plastic_avoided_kg_yr == 1980.0
    assert res.status == "MICROPLASTIC_FREE_SOIL_CERTIFIED"


def test_microplastic_contamination_detected():
    """High residual microplastic (> 5 particles/kg) fails certification."""
    engine = MicroplasticFreeAuditEngine()
    res = engine.audit_soil_plastic(soil_microplastic_particles_kg=18.5)
    assert res.microplastic_free_certified is False
    assert res.status == "MICROPLASTIC_CONTAMINATION_DETECTED"
