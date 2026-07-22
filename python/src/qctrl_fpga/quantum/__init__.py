"""
Quantum physics models and gate sequences.

This module provides realistic quantum mechanical simulations
matching real quantum computing systems (e.g., IBM Quantum).
"""

from qctrl_fpga.quantum.rabi import RabiOscillator
from qctrl_fpga.quantum.gates import QuantumGateLibrary
from qctrl_fpga.quantum.characterization import (
    RabiCharacterizer,
    RamseyCharacterizer,
    T1Characterizer,
    T2Characterizer,
)

__all__ = [
    "RabiOscillator",
    "QuantumGateLibrary",
    "RabiCharacterizer",
    "RamseyCharacterizer",
    "T1Characterizer",
    "T2Characterizer",
]
