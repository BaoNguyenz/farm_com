"""
Electronic Nose (E-Nose) Multi-Channel MOS VOC & Early Spoilage Array Engine.

Models non-destructive cold-room gas-phase volatile organic compound (VOC) sensing:
- Metal Oxide Semiconductor (MOS) channels: Ethanol, Acetaldehyde, Ethyl Acetate.
- Early anaerobic off-flavor & Botrytis cinerea fungal rot discriminant index.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class ENoseTelemetry(BaseModel):
    """Multi-channel VOC signature and early rot classification."""
    ethanol_ppm: float
    acetaldehyde_ppm: float
    ethyl_acetate_ppm: float
    spoilage_discriminant_score: float
    early_rot_detected: bool
    enose_status: str


@dataclass
class ENoseVOCArrayEngine:
    """
    Evaluates MOS sensor array VOC readings for early fungal rot & fermentation.
    """

    def evaluate_voc_signature(
        self,
        ethanol_ppm: float = 0.8,
        acetaldehyde_ppm: float = 0.3,
        ethyl_acetate_ppm: float = 0.2,
    ) -> ENoseTelemetry:
        """
        Computes weighted discriminant spoilage score from MOS VOC channels.
        Fresh berries: score < 2.5. Early Botrytis/anaerobic onset: score >= 2.5.
        """
        score = 0.6 * ethanol_ppm + 1.4 * acetaldehyde_ppm + 1.8 * ethyl_acetate_ppm
        rot_detected = score >= 2.5
        status = "CRITICAL_EARLY_SPOILAGE_VOC_DETECTED" if rot_detected else "FRESH_AROMA_PROFILE"

        return ENoseTelemetry(
            ethanol_ppm=ethanol_ppm,
            acetaldehyde_ppm=acetaldehyde_ppm,
            ethyl_acetate_ppm=ethyl_acetate_ppm,
            spoilage_discriminant_score=round(score, 2),
            early_rot_detected=rot_detected,
            enose_status=status,
        )
