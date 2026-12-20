"""Exact open-quantum-system solvers for a 3-qubit Heisenberg XXZ spin chain."""

from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np
from scipy.linalg import expm


SX = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
SY = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex)
SZ = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
I2 = np.eye(2, dtype=complex)


def _kron3(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    return np.kron(np.kron(a, b), c)


def _op_on(op: np.ndarray, site: int) -> np.ndarray:
    mats = [I2, I2, I2]
    mats[site] = op
    return _kron3(*mats)


def build_heisenberg_hamiltonian(
    omega0: float = 1.0,
    j_coupling: float = 0.6,
    delta: float = 0.8,
) -> np.ndarray:
    """Build 3-qubit open-boundary Heisenberg XXZ Hamiltonian with longitudinal bias."""
    h = 0.5 * omega0 * (_op_on(SZ, 0) + _op_on(SZ, 1) + _op_on(SZ, 2))
    for i in (0, 1):
        h += j_coupling * (
            _op_on(SX, i) @ _op_on(SX, i + 1)
            + _op_on(SY, i) @ _op_on(SY, i + 1)
            + delta * (_op_on(SZ, i) @ _op_on(SZ, i + 1))
        )
    return 0.5 * (h + h.conj().T)


def gibbs_state(hamiltonian: np.ndarray, beta: float) -> np.ndarray:
    """Exact thermal Gibbs density matrix exp(-beta * H) / Z."""
    evals, evecs = np.linalg.eigh(hamiltonian)
    shifted = -beta * (evals - np.min(evals))
    weights = np.exp(shifted)
    weights /= np.sum(weights)
    rho = (evecs * weights) @ evecs.conj().T
    return 0.5 * (rho + rho.conj().T)


def rotate_state_ry(rho: np.ndarray, theta: float) -> np.ndarray:
    """Apply collective single-qubit Y-rotation U(theta) = exp(-i * theta/2 * sum sigma_y)."""
    gen = 0.5 * (_op_on(SY, 0) + _op_on(SY, 1) + _op_on(SY, 2))
    u = expm(-1.0j * theta * gen)
    out = u @ rho @ u.conj().T
    return 0.5 * (out + out.conj().T)


def schur_horn_unitary(
    rho_diag_eigvecs: np.ndarray,
    modes: dict[str, np.ndarray],
    mode_idx: int = 1,
) -> np.ndarray:
    """Return optimal unitary U* mapping ascending rho eigenbasis to ascending l_k eigenbasis."""
    l_mat = modes["left"][mode_idx].reshape((8, 8), order="F")
    l_herm = 0.5 * (l_mat + l_mat.conj().T)
    _, l_evecs = np.linalg.eigh(l_herm)
    u_opt = l_evecs @ rho_diag_eigvecs.conj().T
    # Fix global phase so logm stays well-conditioned on SU(8)
    det = np.linalg.det(u_opt)
    if abs(det) > 1e-12:
        u_opt = u_opt / (det ** (1.0 / 8.0))
    return u_opt


def schur_horn_interpolate(
    rho: np.ndarray,
    hamiltonian: np.ndarray,
    modes: dict[str, np.ndarray],
    s: float,
    mode_idx: int = 1,
) -> np.ndarray:
    """Geodesic unitary interpolation U(s) = exp(s * A) rho exp(-s * A) for s in [0, 1]."""
    from scipy.linalg import logm

    _, h_evecs = np.linalg.eigh(hamiltonian)
    # H eigenvalues are ascending -> Boltzmann weights are descending, so reverse columns
    u_opt = schur_horn_unitary(h_evecs[:, ::-1], modes, mode_idx=mode_idx)
    gen = logm(u_opt)
    gen = 0.5 * (gen - gen.conj().T)  # enforce exact skew-Hermitian generator
    u_s = expm(float(s) * gen)
    out = u_s @ rho @ u_s.conj().T
    return 0.5 * (out + out.conj().T)


def _bose_einstein(omega: float, beta: float) -> float:
    x = beta * omega
    if x > 50.0:
        return 0.0
    if x < 1e-8:
        return 1.0 / max(x, 1e-8)
    return 1.0 / math.expm1(x)


def _jump_superop(l_op: np.ndarray) -> np.ndarray:
    """Column-stacking superoperator for D[L](rho) = L rho L^dag - 0.5 {L^dag L, rho}."""
    d = l_op.shape[0]
    ident = np.eye(d, dtype=complex)
    ldag_l = l_op.conj().T @ l_op
    return (
        np.kron(l_op.conj(), l_op)
        - 0.5 * np.kron(ident, ldag_l)
        - 0.5 * np.kron(ldag_l.T, ident)
    )


def build_davies_liouvillian(
    hamiltonian: np.ndarray,
    beta_bath: float,
    gamma0: float = 0.35,
) -> tuple[np.ndarray, np.ndarray]:
    """Build unitary generator (-i[H, .]) and exact detailed-balance Davies dissipator."""
    d = hamiltonian.shape[0]
    ident = np.eye(d, dtype=complex)
    l_unitary = -1.0j * (np.kron(ident, hamiltonian) - np.kron(hamiltonian.T, ident))

    evals, evecs = np.linalg.eigh(hamiltonian)
    # Asymmetric boundary coupling excites both symmetric and antisymmetric sectors
    s_coup = _op_on(SX, 0) + 0.65 * _op_on(SX, 2)
    s_eig = evecs.conj().T @ s_coup @ evecs

    l_diss = np.zeros((d * d, d * d), dtype=complex)
    for a in range(d):
        for b in range(d):
            if a == b:
                continue
            mat_el = abs(s_eig[a, b]) ** 2
            if mat_el < 1e-12:
                continue
            delta_e = evals[b] - evals[a]
            if abs(delta_e) < 1e-9:
                rate = gamma0 * mat_el * (1.0 / max(beta_bath, 1e-4))
            elif delta_e > 0.0:
                rate = gamma0 * mat_el * (_bose_einstein(delta_e, beta_bath) + 1.0)
            else:
                rate = gamma0 * mat_el * _bose_einstein(-delta_e, beta_bath)
            if rate > 1e-14:
                jump = np.outer(evecs[:, a], evecs[:, b].conj())
                l_diss += rate * _jump_superop(jump)

    return l_unitary, l_diss


@dataclass
class SpinChainSystem:
    """Bundled 3-qubit Heisenberg XXZ open quantum system."""

    hamiltonian: np.ndarray
    beta_bath: float
    gamma0: float
    rho_th: np.ndarray
    l_unitary: np.ndarray
    l_diss: np.ndarray
    liouvillian: np.ndarray

    @classmethod
    def create(
        cls,
        omega0: float = 1.0,
        j_coupling: float = 0.6,
        delta: float = 0.8,
        beta_bath: float = 2.4,
        gamma0: float = 0.35,
    ) -> "SpinChainSystem":
        h = build_heisenberg_hamiltonian(omega0=omega0, j_coupling=j_coupling, delta=delta)
        rho_th = gibbs_state(h, beta_bath)
        l_u, l_d = build_davies_liouvillian(h, beta_bath=beta_bath, gamma0=gamma0)
        return cls(
            hamiltonian=h,
            beta_bath=beta_bath,
            gamma0=gamma0,
            rho_th=rho_th,
            l_unitary=l_u,
            l_diss=l_d,
            liouvillian=l_u + l_d,
        )


def liouvillian_eigenmodes(liouvillian: np.ndarray) -> dict[str, np.ndarray]:
    """Compute sorted eigenvalues and biorthogonal left/right eigenvectors of L."""
    evals, right_vecs = np.linalg.eig(liouvillian)
    idx = np.argsort(-np.real(evals))
    evals = evals[idx]
    right_vecs = right_vecs[:, idx]
    left_vecs = np.linalg.inv(right_vecs)
    return {"evals": evals, "right": right_vecs, "left": left_vecs}


def slow_mode_overlap(rho0: np.ndarray, modes: dict[str, np.ndarray], mode_idx: int = 1) -> float:
    """Compute magnitude |c_k| of initial-state projection onto Liouvillian eigenmode k."""
    v0 = rho0.reshape(-1, order="F")
    coeffs = modes["left"] @ v0
    return float(abs(coeffs[mode_idx]))


def trace_distance(rho: np.ndarray, sigma: np.ndarray) -> float:
    """Exact trace distance D(rho, sigma) = 0.5 * ||rho - sigma||_1."""
    diff = 0.5 * ((rho - sigma) + (rho - sigma).conj().T)
    evals = np.linalg.eigvalsh(diff)
    return float(0.5 * np.sum(np.abs(evals)))


def relative_entropy(rho: np.ndarray, sigma: np.ndarray) -> float:
    """Quantum relative entropy S(rho || sigma) = Tr[rho (ln rho - ln sigma)]."""
    e_r, v_r = np.linalg.eigh(0.5 * (rho + rho.conj().T))
    e_s, v_s = np.linalg.eigh(0.5 * (sigma + sigma.conj().T))
    e_r = np.maximum(e_r, 1e-15)
    e_s = np.maximum(e_s, 1e-15)
    log_r = (v_r * np.log(e_r)) @ v_r.conj().T
    log_s = (v_s * np.log(e_s)) @ v_s.conj().T
    val = float(np.real(np.trace(rho @ (log_r - log_s))))
    return max(0.0, val)


def coherence_l1(rho: np.ndarray, hamiltonian: np.ndarray) -> float:
    """Energy-eigenbasis l1-norm of quantum coherence C_{l1}(rho)."""
    _, evecs = np.linalg.eigh(hamiltonian)
    rho_e = evecs.conj().T @ rho @ evecs
    off_diag = rho_e - np.diag(np.diag(rho_e))
    return float(np.sum(np.abs(off_diag)))


def energy_variance(rho: np.ndarray, hamiltonian: np.ndarray) -> float:
    """Energy variance Var(H) = <H^2> - <H>^2 (exact thermal QFI for Gibbs states)."""
    e1 = float(np.real(np.trace(rho @ hamiltonian)))
    e2 = float(np.real(np.trace(rho @ (hamiltonian @ hamiltonian))))
    return max(0.0, e2 - e1 * e1)


def evolve_markovian_exact(
    sys: SpinChainSystem,
    rho0: np.ndarray,
    t_grid: np.ndarray,
) -> list[np.ndarray]:
    """Exact Markovian GKSL evolution via matrix exponential steps."""
    dt = float(t_grid[1] - t_grid[0])
    prop = expm(sys.liouvillian * dt)
    vec = rho0.reshape(-1, order="F")
    states: list[np.ndarray] = []
    for i in range(len(t_grid)):
        if i > 0:
            vec = prop @ vec
        rho = vec.reshape((8, 8), order="F")
        states.append(0.5 * (rho + rho.conj().T))
    return states


def memory_rate_kernel(t: float, kappa: float = 0.65, eta: float = 0.35, omega_m: float = 2.1) -> float:
    """Non-Markovian time-dependent modulation f(t) = 1 + kappa * exp(-eta*t) * cos(omega_m*t)."""
    return 1.0 + kappa * math.exp(-eta * t) * math.cos(omega_m * t)


def evolve_nonmarkovian_rk4(
    sys: SpinChainSystem,
    rho0: np.ndarray,
    t_grid: np.ndarray,
    kappa: float = 0.65,
    eta: float = 0.35,
    omega_m: float = 2.1,
    substeps: int = 4,
) -> list[np.ndarray]:
    """Time-local non-Markovian master equation d rho/dt = (L_u + f(t) L_d) rho via RK4."""
    vec = rho0.reshape(-1, order="F").copy()
    states: list[np.ndarray] = [rho0.copy()]
    l_u, l_d = sys.l_unitary, sys.l_diss

    for i in range(len(t_grid) - 1):
        t = float(t_grid[i])
        h = float(t_grid[i + 1] - t_grid[i]) / substeps
        for _ in range(substeps):
            k1 = (l_u + memory_rate_kernel(t, kappa, eta, omega_m) * l_d) @ vec
            k2 = (l_u + memory_rate_kernel(t + 0.5 * h, kappa, eta, omega_m) * l_d) @ (vec + 0.5 * h * k1)
            k3 = (l_u + memory_rate_kernel(t + 0.5 * h, kappa, eta, omega_m) * l_d) @ (vec + 0.5 * h * k2)
            k4 = (l_u + memory_rate_kernel(t + h, kappa, eta, omega_m) * l_d) @ (vec + h * k3)
            vec = vec + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            t += h
        rho = vec.reshape((8, 8), order="F")
        states.append(0.5 * (rho + rho.conj().T))
    return states


def find_crossing_time(t_grid: np.ndarray, d_hot: np.ndarray, d_cold: np.ndarray) -> float | None:
    """Find first crossing time t_M where initially farther state becomes closer (d_hot < d_cold)."""
    if d_hot[0] <= d_cold[0]:
        return None
    diff = d_hot - d_cold
    for i in range(1, len(diff)):
        if diff[i - 1] > 0.0 and diff[i] <= 0.0:
            frac = diff[i - 1] / (diff[i - 1] - diff[i])
            return float(t_grid[i - 1] + frac * (t_grid[i] - t_grid[i - 1]))
    return None
