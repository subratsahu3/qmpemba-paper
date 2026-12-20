"""Quantum Mpemba Effect & Non-Markovian Spin-Chain Thermalization Engine."""

from .engine import (
    SpinChainSystem,
    build_davies_liouvillian,
    build_heisenberg_hamiltonian,
    coherence_l1,
    evolve_markovian_exact,
    evolve_nonmarkovian_rk4,
    find_crossing_time,
    gibbs_state,
    liouvillian_eigenmodes,
    relative_entropy,
    rotate_state_ry,
    trace_distance,
)

__all__ = [
    "SpinChainSystem",
    "build_davies_liouvillian",
    "build_heisenberg_hamiltonian",
    "coherence_l1",
    "evolve_markovian_exact",
    "evolve_nonmarkovian_rk4",
    "find_crossing_time",
    "gibbs_state",
    "liouvillian_eigenmodes",
    "relative_entropy",
    "rotate_state_ry",
    "trace_distance",
]
