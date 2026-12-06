"""
Stem-Boring Pest Vibro-Acoustic Piezo-Accelerometer Detection Engine.

Models spectral FFT discrimination of wood/stem-boring larvae chewing impulses (1.2-3.5 kHz)
versus low-frequency wind sway (< 120 Hz):
- Signal-to-Noise Ratio (SNR dB) chewing impulse detector.
- Early concealed stem-borer infestation alert before external wilting.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class VibroPestResult(BaseModel):
    """Vibro-acoustic stem-borer detection telemetry."""
    chewing_band_power_db: float
    wind_noise_floor_db: float
    snr_db: float
    borer_infestation_detected: bool
    detector_status: str


@dataclass
class VibroPestDetectorEngine:
    """
    Discriminates stem-borer chewing vibrations from ambient wind sway.
    """

    def analyze_stem_vibrations(
        self,
        chewing_band_power_db: float = -48.0,
        wind_noise_floor_db: float = -65.0,
    ) -> VibroPestResult:
        """
        Detects concealed stem-boring larvae when 1.2-3.5 kHz SNR >= 10 dB.
        """
        snr = chewing_band_power_db - wind_noise_floor_db
        detected = snr >= 10.0 and chewing_band_power_db > -55.0
        status = "CONCEALED_STEM_BORER_DETECTED" if detected else "CLEAN_STEM_NO_BORER"

        return VibroPestResult(
            chewing_band_power_db=chewing_band_power_db,
            wind_noise_floor_db=wind_noise_floor_db,
            snr_db=round(snr, 1),
            borer_infestation_detected=detected,
            detector_status=status,
        )
