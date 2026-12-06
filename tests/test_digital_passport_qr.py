"""
Unit test suite for GS1 Digital Link QR & Digital Product Passport Engine.
"""

from backend.core.digital_passport_qr import DigitalPassportQREngine


def test_gs1_digital_link_and_sha256_integrity():
    """Verify GS1 Digital Link URI format and 64-char SHA-256 provenance digest."""
    engine = DigitalPassportQREngine()
    res = engine.issue_passport(gtin="08938501234567", lot_id="LOT-001")

    assert res.gs1_digital_link_uri == "https://id.farmcom.vn/01/08938501234567/10/LOT-001"
    assert len(res.custody_sha256) == 64
    assert res.passport_valid is True
