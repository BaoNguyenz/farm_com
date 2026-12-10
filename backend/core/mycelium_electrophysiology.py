"""
Mycelium Hyphal Electrophysiology & Action-Potential Signaling Engine.

Models extracellular spike trains (0.5 - 5.0 mV) across arbuscular mycorrhizal
networks to detect early root-zone pathogen attack or nutrient depletion.
"""

from pydantic import BaseModel, Field


class MyceliumSignalResult(BaseModel):
    """Telemetry output for hyphal electrophysiological monitoring."""

    spike_amplitude_mv: float = Field(..., description="Mean hyphal action potential (mV)")
    spike_frequency_hz: float = Field(..., description="Spiking frequency (Hz)")
    hyphal_connectivity_idx: float = Field(..., description="Network percolation index (0-1)")
    stress_wave_detected: bool = Field(..., description="True if spike_amplitude_mv >= 3.2 or frequency >= 0.45 Hz")
    network_healthy: bool = Field(..., description="True if hyphal_connectivity_idx >= 0.65")
    status: str = Field(..., description="Mycelial bio-signaling verdict")


class MyceliumElectrophysiologyEngine:
    """Decodes fungal hyphal action potentials for early rhizosphere diagnostics."""

    def decode_hyphal_spikes(
        self,
        spike_amplitude_mv: float = 1.6,
        spike_frequency_hz: float = 0.18,
        hyphal_connectivity_idx: float = 0.84,
    ) -> MyceliumSignalResult:
        """Evaluates hyphal network connectivity and bio-electrical stress waves."""
        stress_wave = spike_amplitude_mv >= 3.2 or spike_frequency_hz >= 0.45
        network_healthy = hyphal_connectivity_idx >= 0.65

        if not network_healthy:
            status = "HYPHAL_NETWORK_FRAGMENTED_INOCULATE"
        elif stress_wave:
            status = "MYCELIAL_STRESS_WAVE_ALERT"
        else:
            status = "MYCELIAL_SYMBIOSIS_HARMONIOUS"

        return MyceliumSignalResult(
            spike_amplitude_mv=round(spike_amplitude_mv, 2),
            spike_frequency_hz=round(spike_frequency_hz, 3),
            hyphal_connectivity_idx=round(hyphal_connectivity_idx, 2),
            stress_wave_detected=stress_wave,
            network_healthy=network_healthy,
            status=status,
        )
