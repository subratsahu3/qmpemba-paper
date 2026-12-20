"""Run exact Quantum Mpemba & non-Markovian experiments and generate 4 publication figures."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from qmpemba.engine import (
    SpinChainSystem,
    coherence_l1,
    energy_variance,
    evolve_markovian_exact,
    evolve_nonmarkovian_rk4,
    find_crossing_time,
    gibbs_state,
    liouvillian_eigenmodes,
    memory_rate_kernel,
    relative_entropy,
    schur_horn_interpolate,
    slow_mode_overlap,
    trace_distance,
)

RESULTS = ROOT / "results"
FIGS = ROOT / "figures"


def style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FAFAFC",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11.2,
            "axes.titleweight": "bold",
            "legend.frameon": True,
            "legend.facecolor": "#FFFFFF",
            "legend.edgecolor": "#E2E8F0",
        }
    )


def save_fig(fig: plt.Figure, stem: str) -> None:
    fig.savefig(FIGS / f"{stem}.svg", format="svg", bbox_inches="tight")
    fig.savefig(FIGS / f"{stem}.png", format="png", dpi=240, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    style()
    t0 = time.perf_counter()

    sys_q = SpinChainSystem.create(omega0=1.0, j_coupling=0.6, delta=0.8, beta_bath=2.4, gamma0=0.35)
    modes = liouvillian_eigenmodes(sys_q.liouvillian)
    evals = modes["evals"]
    gap = float(-np.real(evals[1]))

    beta_hot, beta_cold = 0.35, 0.60
    rho_hot_raw = gibbs_state(sys_q.hamiltonian, beta_hot)
    rho_cold = gibbs_state(sys_q.hamiltonian, beta_cold)

    # Sweep geodesic Schur-Horn unitary parameter s in [0, 1] suppressing |c_1(s)|
    s_grid = np.linspace(0.0, 1.0, 51)
    c1_vals = np.array([slow_mode_overlap(schur_horn_interpolate(rho_hot_raw, sys_q.hamiltonian, modes, float(s)), modes, 1) for s in s_grid])
    coh_vals = np.array([coherence_l1(schur_horn_interpolate(rho_hot_raw, sys_q.hamiltonian, modes, float(s)), sys_q.hamiltonian) for s in s_grid])

    c1_cold = slow_mode_overlap(rho_cold, modes, 1)
    c1_hot_raw = slow_mode_overlap(rho_hot_raw, modes, 1)

    opt_idx = int(np.argmin(c1_vals))
    s_opt = float(s_grid[opt_idx])
    rho_hot_opt = schur_horn_interpolate(rho_hot_raw, sys_q.hamiltonian, modes, s_opt)

    t_grid = np.linspace(0.0, 55.0, 276)
    st_hot_raw = evolve_markovian_exact(sys_q, rho_hot_raw, t_grid)
    st_cold = evolve_markovian_exact(sys_q, rho_cold, t_grid)
    st_hot_opt = evolve_markovian_exact(sys_q, rho_hot_opt, t_grid)

    d_hot_raw = np.array([trace_distance(r, sys_q.rho_th) for r in st_hot_raw])
    d_cold = np.array([trace_distance(r, sys_q.rho_th) for r in st_cold])
    d_hot_opt = np.array([trace_distance(r, sys_q.rho_th) for r in st_hot_opt])

    s_hot_raw = np.array([relative_entropy(r, sys_q.rho_th) for r in st_hot_raw])
    s_cold = np.array([relative_entropy(r, sys_q.rho_th) for r in st_cold])
    s_hot_opt = np.array([relative_entropy(r, sys_q.rho_th) for r in st_hot_opt])

    c_hot_opt = np.array([coherence_l1(r, sys_q.hamiltonian) for r in st_hot_opt])
    var_hot_raw = np.array([energy_variance(r, sys_q.hamiltonian) for r in st_hot_raw])
    var_cold = np.array([energy_variance(r, sys_q.hamiltonian) for r in st_cold])
    var_hot_opt = np.array([energy_variance(r, sys_q.hamiltonian) for r in st_hot_opt])

    t_cross_vs_hot = find_crossing_time(t_grid, d_hot_opt, d_hot_raw)
    t_cross_d = find_crossing_time(t_grid, d_hot_opt, d_cold)
    t_cross_s = find_crossing_time(t_grid, s_hot_opt, s_hot_raw)

    # Non-Markovian memory-kernel comparison (kappa=1.85 yields negative rate = genuine information backflow)
    nm_kappa, nm_eta, nm_omega = 1.85, 0.28, 2.1
    st_hot_nm = evolve_nonmarkovian_rk4(sys_q, rho_hot_opt, t_grid, kappa=nm_kappa, eta=nm_eta, omega_m=nm_omega)
    st_cold_nm = evolve_nonmarkovian_rk4(sys_q, rho_cold, t_grid, kappa=nm_kappa, eta=nm_eta, omega_m=nm_omega)
    d_hot_nm = np.array([trace_distance(r, sys_q.rho_th) for r in st_hot_nm])
    d_cold_nm = np.array([trace_distance(r, sys_q.rho_th) for r in st_cold_nm])
    t_cross_nm = find_crossing_time(t_grid, d_hot_nm, d_cold_nm)

    # BLP non-Markovianity proxy between (rho_hot_opt, rho_cold)
    pair_d_nm = np.array([trace_distance(a, b) for a, b in zip(st_hot_nm, st_cold_nm)])
    blp_backflow = float(np.sum(np.maximum(0.0, np.diff(pair_d_nm))))
    kernel_vals = np.array([memory_rate_kernel(float(t), nm_kappa, nm_eta, nm_omega) for t in t_grid])
    min_eig_nm = float(min(np.min(np.linalg.eigvalsh(r)) for r in st_hot_nm))

    # Time to reach D <= 0.05
    def hit_time(arr: np.ndarray, thr: float = 0.05) -> float:
        idx = np.where(arr <= thr)[0]
        return float(t_grid[idx[0]]) if len(idx) else float(t_grid[-1])

    tau_hot_raw = hit_time(d_hot_raw, 0.05)
    tau_cold = hit_time(d_cold, 0.05)
    tau_hot_opt = hit_time(d_hot_opt, 0.05)
    tau_hot_nm = hit_time(d_hot_nm, 0.05)

    # 2D sweep over (beta_hot, s) for crossing map vs. unrotated hot state
    betas = np.linspace(0.15, 0.90, 6)
    s_sweep = np.linspace(0.0, 1.0, 11)
    sweep_rows = []
    cross_grid = np.full((len(betas), len(s_sweep)), np.nan)
    for i, bh in enumerate(betas):
        rh = gibbs_state(sys_q.hamiltonian, float(bh))
        st_raw_b = evolve_markovian_exact(sys_q, rh, t_grid)
        d_raw_b = np.array([trace_distance(r, sys_q.rho_th) for r in st_raw_b])
        for j, sv in enumerate(s_sweep):
            rrot = schur_horn_interpolate(rh, sys_q.hamiltonian, modes, float(sv))
            st_r = evolve_markovian_exact(sys_q, rrot, t_grid)
            dr = np.array([trace_distance(r, sys_q.rho_th) for r in st_r])
            tc = find_crossing_time(t_grid, dr, d_raw_b)
            ov = slow_mode_overlap(rrot, modes, 1)
            if tc is not None:
                cross_grid[i, j] = tc
            sweep_rows.append(
                {
                    "beta_hot": round(float(bh), 3),
                    "s_geodesic": round(float(sv), 3),
                    "slow_mode_c1": ov,
                    "coherence_l1_0": coherence_l1(rrot, sys_q.hamiltonian),
                    "crossing_time": tc if tc is not None else -1.0,
                }
            )

    # Save CSVs and JSON
    with open(RESULTS / "trajectories.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t", "D_hot_raw", "D_cold", "D_hot_opt", "D_hot_nm", "S_hot_raw", "S_cold", "S_hot_opt", "C_hot_opt", "VarH_hot_opt"])
        for i in range(len(t_grid)):
            w.writerow([
                f"{t_grid[i]:.3f}",
                f"{d_hot_raw[i]:.6f}", f"{d_cold[i]:.6f}", f"{d_hot_opt[i]:.6f}", f"{d_hot_nm[i]:.6f}",
                f"{s_hot_raw[i]:.6f}", f"{s_cold[i]:.6f}", f"{s_hot_opt[i]:.6f}",
                f"{c_hot_opt[i]:.6f}", f"{var_hot_opt[i]:.6f}",
            ])

    with open(RESULTS / "sweep.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sweep_rows[0].keys()))
        w.writeheader()
        w.writerows(sweep_rows)

    summary = {
        "hamiltonian": {"omega0": 1.0, "J": 0.6, "Delta": 0.8},
        "beta_bath": 2.4,
        "beta_hot": beta_hot,
        "beta_cold": beta_cold,
        "liouvillian_gap": gap,
        "s_opt": s_opt,
        "c1_hot_raw": c1_hot_raw,
        "c1_cold": c1_cold,
        "c1_hot_opt": float(c1_vals[opt_idx]),
        "c1_reduction_pct": float((1.0 - c1_vals[opt_idx] / c1_hot_raw) * 100.0),
        "coherence_l1_opt_0": float(coh_vals[opt_idx]),
        "D0_hot_raw": float(d_hot_raw[0]),
        "D0_cold": float(d_cold[0]),
        "D0_hot_opt": float(d_hot_opt[0]),
        "crossing_time_vs_hot_raw": t_cross_vs_hot,
        "crossing_time_trace_vs_cold": t_cross_d,
        "crossing_time_relent_vs_hot_raw": t_cross_s,
        "crossing_time_trace_nonmarkov": t_cross_nm,
        "tau_005_hot_raw": tau_hot_raw,
        "tau_005_cold": tau_cold,
        "tau_005_hot_opt": tau_hot_opt,
        "tau_005_hot_nm": tau_hot_nm,
        "blp_backflow_measure": blp_backflow,
        "nonmarkov_min_eig": min_eig_nm,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Figure 1: Liouvillian spectrum + Unitary suppression of |c_1(theta)|
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.2))
    ax1.scatter(np.real(evals), np.imag(evals), s=36, color="#0891B2", alpha=0.82, edgecolors="#0F172A", lw=0.4)
    ax1.axvline(-gap, color="#EF4444", ls="--", lw=1.4, label=rf"Spectral gap $-\mathrm{{Re}}(\lambda_1) = {gap:.3f}$")
    ax1.scatter([np.real(evals[0])], [np.imag(evals[0])], s=75, color="#10B981", marker="*", zorder=5, label=r"Steady state $\lambda_0 = 0$")
    ax1.set_title("A. Exact 64×64 Davies Liouvillian Spectrum")
    ax1.set_xlabel(r"$\mathrm{Re}(\lambda_k)$ (Decay Rate)")
    ax1.set_ylabel(r"$\mathrm{Im}(\lambda_k)$ (Coherent Freq.)")
    ax1.grid(True)
    ax1.legend(loc="upper left", fontsize=8.4)

    ax2.plot(s_grid, c1_vals, color="#7C3AED", lw=2.2, label=r"Hot rotated $|c_1(s)|$")
    ax2.axhline(c1_cold, color="#3B82F6", ls="--", lw=1.5, label=rf"Cold state ($\beta={beta_cold}$) $|c_1| = {c1_cold:.3f}$")
    ax2.scatter([s_opt], [c1_vals[opt_idx]], color="#EF4444", s=65, zorder=5, label=rf"Optimum $s^*={s_opt:.2f}$ ($|c_1|={c1_vals[opt_idx]:.3f}$)")
    ax2.set_title(r"B. Schur–Horn Suppression of Slow Mode $|c_1(s)|$")
    ax2.set_xlabel(r"Unitary Geodesic Parameter $s \in [0, 1]$")
    ax2.set_ylabel(r"Slow-Mode Overlap $|c_1|$")
    ax2.grid(True)
    ax2.legend(loc="upper right", fontsize=8.4)
    fig.tight_layout()
    save_fig(fig, "fig1_liouvillian_and_overlap")

    # Figure 2: Quantum Mpemba crossing (Trace Distance & Relative Entropy)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.2))
    ax1.plot(t_grid, d_hot_raw, color="#EF4444", ls="--", lw=1.8, label=rf"Hot thermal ($\beta={beta_hot}$)")
    ax1.plot(t_grid, d_cold, color="#3B82F6", lw=2.1, label=rf"Cold thermal ($\beta={beta_cold}$)")
    ax1.plot(t_grid, d_hot_opt, color="#06B6D4", lw=2.3, label=r"Hot SH-rotated ($U^*$)")
    if t_cross_vs_hot is not None:
        tc_val = float(np.interp(t_cross_vs_hot, t_grid, d_hot_raw))
        ax1.axvline(t_cross_vs_hot, color="#0F172A", ls=":", lw=1.2)
        ax1.scatter([t_cross_vs_hot], [tc_val], color="#10B981", s=65, zorder=5, label=rf"Cross vs. hot $t_M={t_cross_vs_hot:.2f}$")
    if t_cross_d is not None:
        tcd_val = float(np.interp(t_cross_d, t_grid, d_cold))
        ax1.scatter([t_cross_d], [tcd_val], color="#7C3AED", s=65, zorder=5, label=rf"Cross vs. cold $t_C={t_cross_d:.2f}$")
    ax1.set_yscale("log")
    ax1.set_title(r"A. Trace Distance $D(\rho(t), \rho_{\mathrm{th}})$ (Markovian)")
    ax1.set_xlabel(r"Time $t$ ($\omega_0^{-1}$)")
    ax1.set_ylabel(r"Trace Distance (log scale)")
    ax1.grid(True, which="both", alpha=0.6)
    ax1.legend(loc="upper right", fontsize=8.0)

    ax2.plot(t_grid, s_hot_raw, color="#EF4444", ls="--", lw=1.8, label="Hot thermal")
    ax2.plot(t_grid, s_cold, color="#3B82F6", lw=2.1, label="Cold thermal")
    ax2.plot(t_grid, s_hot_opt, color="#06B6D4", lw=2.3, label=r"Hot SH-rotated ($U^*$)")
    if t_cross_s is not None:
        ts_val = float(np.interp(t_cross_s, t_grid, s_hot_raw))
        ax2.scatter([t_cross_s], [ts_val], color="#10B981", s=65, zorder=5, label=rf"Crossing $t_S={t_cross_s:.2f}$")
    ax2.set_title(r"B. Quantum Relative Entropy $S(\rho(t)\|\rho_{\mathrm{th}})$")
    ax2.set_xlabel(r"Time $t$ ($\omega_0^{-1}$)")
    ax2.set_ylabel(r"Relative Entropy (nats)")
    ax2.grid(True)
    ax2.legend(loc="upper right", fontsize=8.2)
    fig.tight_layout()
    save_fig(fig, "fig2_quantum_mpemba_crossing")

    # Figure 3: Non-Markovian memory kernel & BLP backflow + Coherence/Var(H)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.2))
    ax1.plot(t_grid, d_hot_opt, color="#06B6D4", lw=2.0, label="Hot coherent (Markovian)")
    ax1.plot(t_grid, d_hot_nm, color="#7C3AED", lw=2.1, label="Hot coherent (Non-Markovian)")
    ax1.plot(t_grid, d_cold_nm, color="#3B82F6", ls="--", lw=1.8, label="Cold thermal (Non-Markovian)")
    ax1.set_title(r"A. Non-Markovian Memory-Accelerated Thermalization")
    ax1.set_xlabel(r"Time $t$ ($\omega_0^{-1}$)")
    ax1.set_ylabel(r"Trace Distance $D(\rho(t), \rho_{\mathrm{th}})$")
    ax1.grid(True)
    ax1.legend(loc="upper right", fontsize=8.2)

    ax1_in = ax1.inset_axes([0.50, 0.30, 0.45, 0.34])
    ax1_in.plot(t_grid[:120], kernel_vals[:120], color="#EA580C", lw=1.4)
    ax1_in.axhline(0.0, color="#0F172A", lw=0.8, ls=":")
    ax1_in.set_title(r"$f(t)$ kernel", fontsize=7.8)
    ax1_in.tick_params(labelsize=6.8)
    ax1_in.grid(True, alpha=0.4)

    st_half = evolve_markovian_exact(sys_q, schur_horn_interpolate(rho_hot_raw, sys_q.hamiltonian, modes, 0.5), t_grid)
    c_half = np.array([coherence_l1(r, sys_q.hamiltonian) for r in st_half])
    ax2.plot(t_grid, c_half, color="#10B981", lw=2.1, label=r"Coherence $C_{l_1}(t)$ at $s=0.5$")
    ax2.set_title(r"B. Transient Coherence ($s=0.5$) & Energy Variance")
    ax2.set_xlabel(r"Time $t$ ($\omega_0^{-1}$)")
    ax2.set_ylabel(r"$l_1$-Norm Coherence $C_{l_1}$", color="#10B981")
    ax2.tick_params(axis="y", colors="#10B981")
    ax2.grid(True)

    ax2_r = ax2.twinx()
    l_v = ax2_r.plot(t_grid, var_hot_opt, color="#F59E0B", ls="--", lw=1.9, label=r"$\mathrm{Var}(H)$ (Hot coherent)")
    l_vc = ax2_r.plot(t_grid, var_cold, color="#3B82F6", ls=":", lw=1.6, label=r"$\mathrm{Var}(H)$ (Cold)")
    ax2_r.set_ylabel(r"Energy Variance $\mathrm{Var}(H)$", color="#B45309")
    ax2_r.tick_params(axis="y", colors="#B45309")
    h1, lb1 = ax2.get_legend_handles_labels()
    h2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, lb1 + lb2, loc="center right", fontsize=7.9)
    fig.tight_layout()
    save_fig(fig, "fig3_nonmarkovian_and_coherence")

    # Figure 4: 2D Quantum Mpemba Phase Map over (beta_hot, theta)
    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    masked = np.ma.masked_invalid(cross_grid)
    cmap = plt.cm.viridis_r.copy()
    cmap.set_bad(color="#E2E8F0")
    im = ax.imshow(masked, cmap=cmap, aspect="auto", origin="lower")
    ax.set_xticks(range(len(s_sweep)), [f"{sv:.1f}" for sv in s_sweep])
    ax.set_yticks(range(len(betas)), [f"{b:.2f}" for b in betas])
    ax.set_xlabel(r"Schur–Horn Unitary Geodesic Parameter $s$")
    ax.set_ylabel(r"Initial Inverse Temperature $\beta_{\mathrm{hot}}$")
    ax.set_title(r"Quantum Mpemba Crossing Time $t_M$ Phase Diagram (Gray = No Crossing)")
    for i in range(len(betas)):
        for j in range(len(s_sweep)):
            val = cross_grid[i, j]
            if not np.isnan(val):
                ax.text(j, i, f"{val:.1f}", ha="center", va="center", color="#FFFFFF" if val >= 5.1 else "#0F172A", fontsize=7.5, fontweight="bold")
    fig.colorbar(im, ax=ax, label=r"Crossing Time $t_M$ ($\omega_0^{-1}$)")
    fig.tight_layout()
    save_fig(fig, "fig4_mpemba_phase_map")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
