"""
Unit tests for Mycelium Hyphal Electrophysiology Engine.
"""

from backend.core.mycelium_electrophysiology import MyceliumElectrophysiologyEngine


def test_mycelium_harmonious_symbiosis():
    """Nominal 1.6 mV spikes and 0.84 connectivity indicate healthy symbiosis."""
    engine = MyceliumElectrophysiologyEngine()
    res = engine.decode_hyphal_spikes(spike_amplitude_mv=1.6, spike_frequency_hz=0.18, hyphal_connectivity_idx=0.84)
    assert res.network_healthy is True
    assert res.stress_wave_detected is False
    assert res.status == "MYCELIAL_SYMBIOSIS_HARMONIOUS"


def test_mycelium_stress_wave_and_fragmentation():
    """High amplitude spikes trigger stress alert; low connectivity flags fragmentation."""
    engine = MyceliumElectrophysiologyEngine()
    stress = engine.decode_hyphal_spikes(spike_amplitude_mv=4.1, spike_frequency_hz=0.55, hyphal_connectivity_idx=0.8)
    assert stress.stress_wave_detected is True
    assert stress.status == "MYCELIAL_STRESS_WAVE_ALERT"

    frag = engine.decode_hyphal_spikes(hyphal_connectivity_idx=0.42)
    assert frag.network_healthy is False
    assert frag.status == "HYPHAL_NETWORK_FRAGMENTED_INOCULATE"
