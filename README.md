# Q-Mpemba: Schur–Horn Unitary Bounds & Non-Markovian Thermal Acceleration in Spin Chains

**Author:** Subrat Sahu ([@subratsahu3](https://github.com/subratsahu3) · ORCID: [`0009-0003-4409-1389`](https://orcid.org/0009-0003-4409-1389))  
**Affiliation:** Department of Chemistry, Remuna Degree College (Fakir Mohan University), Balasore, Odisha, India  
**Zenodo DOI:** [`10.5281/zenodo.25453598`](https://doi.org/10.5281/zenodo.25453598) · [Live Record](https://zenodo.org/records/25453598) · [Paper Portal](https://subratsahu3.github.io/papers/qmpemba/)

## Overview
Exact open-quantum-system study of a **3-qubit Heisenberg XXZ spin chain** coupled to a detailed-balance **Davies thermal bath** ($\beta_{\text{bath}}=2.4$), quantifying:
- **Exact $64\times64$ Liouvillian spectrum** & spectral gap ($-\mathrm{Re}(\lambda_1)=0.02144\,\omega_0$)
- **Schur–Horn optimal unitary bound** cutting slowest-mode overlap $|c_1|$ by **41.76%** (`0.1430 → 0.0833`)
- **Quantum Mpemba crossings** ($t_M = 3.78\,\omega_0^{-1}$ vs. unrotated hot, $t_C = 51.32\,\omega_0^{-1}$ vs. cold $\beta=0.60$)
- **Verified non-Markovian BLP backflow** ($\mathcal{N}_{\text{BLP}} = 2.12\times10^{-3}$, $\lambda_{\min} \ge 1.66\times10^{-5}$)

## Artifacts
- **PDF Manuscript:** [`QMpemba_NonMarkovian_SpinChain_2026.pdf`](./QMpemba_NonMarkovian_SpinChain_2026.pdf)
- **LaTeX & BibTeX:** [`paper.tex`](./paper.tex), [`references.bib`](./references.bib)
- **Solver & Tests:** [`src/qmpemba/engine.py`](./src/qmpemba/engine.py), [`tests/test_qmpemba.py`](./tests/test_qmpemba.py)
- **Experiments & Figures:** [`scripts/run_experiments.py`](./scripts/run_experiments.py), [`results/summary.json`](./results/summary.json), [`figures/`](./figures/)
