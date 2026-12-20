"""Physical and mathematical invariant tests for the 3-qubit Heisenberg XXZ open system."""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from qmpemba import (
    SpinChainSystem,
    coherence_l1,
    evolve_markovian_exact,
    evolve_nonmarkovian_rk4,
    gibbs_state,
    liouvillian_eigenmodes,
    relative_entropy,
    rotate_state_ry,
    trace_distance,
)


def test_davies_liouvillian_preserves_gibbs_steady_state() -> None:
    sys_q = SpinChainSystem.create()
    v_th = sys_q.rho_th.reshape(-1, order="F")
    residual = np.linalg.norm(sys_q.liouvillian @ v_th)
    assert residual < 1e-11
    modes = liouvillian_eigenmodes(sys_q.liouvillian)
    assert abs(modes["evals"][0]) < 1e-10
    assert np.real(modes["evals"][1]) < -1e-4


def test_unitary_rotation_preserves_spectrum_and_creates_coherence() -> None:
    sys_q = SpinChainSystem.create()
    rho_hot = gibbs_state(sys_q.hamiltonian, beta=0.35)
    rho_rot = rotate_state_ry(rho_hot, theta=1.1)
    assert np.allclose(np.linalg.eigvalsh(rho_hot), np.linalg.eigvalsh(rho_rot), atol=1e-10)
    assert np.isclose(np.trace(rho_rot), 1.0, atol=1e-12)
    assert coherence_l1(rho_hot, sys_q.hamiltonian) < 1e-10
    assert coherence_l1(rho_rot, sys_q.hamiltonian) > 0.2


def test_markovian_cptp_and_relative_entropy_monotonicity() -> None:
    sys_q = SpinChainSystem.create()
    rho0 = rotate_state_ry(gibbs_state(sys_q.hamiltonian, beta=0.35), theta=1.2)
    t_grid = np.linspace(0.0, 65.0, 196)
    states = evolve_markovian_exact(sys_q, rho0, t_grid)

    s_vals = np.array([relative_entropy(r, sys_q.rho_th) for r in states])
    assert np.all(np.diff(s_vals) <= 1e-9)
    for r in states[::15]:
        assert np.allclose(r, r.conj().T, atol=1e-10)
        assert np.isclose(np.trace(r), 1.0, atol=1e-10)
        assert np.min(np.linalg.eigvalsh(r)) >= -1e-10
    assert trace_distance(states[-1], sys_q.rho_th) < 0.05


def test_nonmarkovian_evolution_physical() -> None:
    sys_q = SpinChainSystem.create()
    rho0 = rotate_state_ry(gibbs_state(sys_q.hamiltonian, beta=0.35), theta=1.1)
    t_grid = np.linspace(0.0, 10.0, 101)
    states = evolve_nonmarkovian_rk4(sys_q, rho0, t_grid, kappa=1.45, eta=0.30, omega_m=2.2)
    for r in states[::10]:
        assert np.isclose(np.trace(r), 1.0, atol=1e-8)
        assert np.min(np.linalg.eigvalsh(r)) >= -1e-7
