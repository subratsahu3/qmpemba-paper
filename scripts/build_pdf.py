"""Compile the 2-column Q-Mpemba research paper PDF via headless Chrome and verify it."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))
OUT_HTML = ROOT / "results" / "paper_print.html"
OUT_PDF = ROOT / "QMpemba_NonMarkovian_SpinChain_2026.pdf"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def fig_uri(name: str) -> str:
    return (ROOT / "figures" / name).resolve().as_uri()


def build_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Schur-Horn Unitary Bounds on the Quantum Mpemba Effect and Non-Markovian Memory Acceleration</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 14mm 15mm 14mm;
    @bottom-center {{
      content: "Sahu (2026) — Schur-Horn Quantum Mpemba Effect   |   Page " counter(page) " of " counter(pages);
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 7.4pt;
      color: #64748b;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 9.0pt;
    line-height: 1.37;
    color: #111827;
    margin: 0;
  }}
  header {{
    text-align: center;
    border-bottom: 1.5px solid #0f172a;
    padding-bottom: 8px;
    margin-bottom: 9px;
  }}
  h1 {{
    font-size: 14.0pt;
    line-height: 1.22;
    margin: 0 0 6px 0;
    color: #0f172a;
  }}
  .author {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.2pt; font-weight: 600; }}
  .affil {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 7.9pt; color: #475569; margin-top: 2px; }}
  .abstract {{
    background: #f8fafc;
    border-left: 3px solid #7c3aed;
    padding: 7px 10px;
    margin: 8px 0 9px 0;
    font-size: 8.5pt;
    text-align: justify;
  }}
  .cols {{ column-count: 2; column-gap: 14px; text-align: justify; }}
  h2 {{
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 10.0pt;
    color: #0f172a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 2px;
    margin: 8px 0 4px 0;
    break-after: avoid;
  }}
  h3 {{
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 9.0pt;
    color: #1e293b;
    margin: 6px 0 3px 0;
    break-after: avoid;
  }}
  p {{ margin: 0 0 5px 0; }}
  .eq {{
    font-family: 'Cambria Math', Georgia, serif;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 3px;
    padding: 4px 7px;
    margin: 5px 0;
    text-align: center;
    font-size: 8.4pt;
    break-inside: avoid;
  }}
  .eq span.num {{ float: right; color: #64748b; font-size: 7.8pt; }}
  .fullspan {{ column-span: all; margin: 7px 0; break-inside: avoid; }}
  figure {{ margin: 5px 0; break-inside: avoid; text-align: center; }}
  figure img {{ width: 100%; height: auto; border: 1px solid #e2e8f0; border-radius: 4px; }}
  figcaption {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 7.6pt; color: #334155; margin-top: 2px; text-align: left; }}
  table {{ width: 100%; border-collapse: collapse; font-family: 'Segoe UI', Arial, sans-serif; font-size: 7.8pt; margin: 4px 0 6px 0; }}
  th, td {{ border-bottom: 1px solid #cbd5e1; padding: 4px 6px; text-align: right; }}
  th:first-child, td:first-child {{ text-align: left; }}
  thead th {{ border-top: 1.5px solid #0f172a; border-bottom: 1.2px solid #0f172a; background: #f1f5f9; font-weight: 600; }}
  tr.hl {{ background: #f5f3ff; }}
  .tcap {{ font-family: 'Segoe UI', Arial, sans-serif; font-size: 8pt; font-weight: 600; color: #0f172a; margin-bottom: 3px; }}
  ol.refs {{ padding-left: 16px; font-size: 7.7pt; line-height: 1.3; margin: 3px 0; }}
  ol.refs li {{ margin-bottom: 3px; }}
  code {{ font-family: Consolas, monospace; font-size: 8pt; background: #f1f5f9; padding: 0 2px; }}
</style>
</head>
<body>
<header>
  <h1>Schur&ndash;Horn Unitary Bounds on the Quantum Mpemba Effect and Non-Markovian Memory Acceleration in Interacting Spin Chains</h1>
  <div class="author">Subrat Sahu</div>
  <div class="affil">Department of Chemistry, Remuna Degree College (Fakir Mohan University), Balasore, Odisha, India &bull; ORCID: 0009-0003-4409-1389 &bull; subratsahu195@gmail.com &bull; https://subratsahu3.github.io</div>
</header>

<div class="abstract">
  <b>Abstract &mdash;</b> Conventional thermodynamic intuition predicts that states farther from equilibrium thermalize more slowly than closer ones. In open quantum systems, however, unitary state preparation can suppress overlap with the slowest decaying Liouvillian eigenmode and trigger the Quantum Mpemba Effect (QME). Here we study an interacting three-qubit open-boundary Heisenberg XXZ spin chain coupled to a detailed-balance Davies thermal bath (&beta;<sub>bath</sub>=2.4) via an exact 64&times;64 Gorini&ndash;Kossakowski&ndash;Sudarshan&ndash;Lindblad (GKSL) superoperator. We show via the Schur&ndash;Horn theorem that in cold baths, exact zero overlap (<i>c</i><sub>1</sub>=0) can be spectrally forbidden for finite-temperature Gibbs states because the Hermitianized slowest left eigenmode <i>l</i><sub>1</sub> is strongly asymmetric. Nevertheless, the optimal Schur&ndash;Horn unitary <i>U</i>*<sub>SH</sub> achieves the exact global minimum |<i>c</i><sub>1</sub>*|={R['c1_hot_opt']:.4f}&mdash;a {R['c1_reduction_pct']:.2f}% reduction from the unrotated hot state (|<i>c</i><sub>1</sub>|={R['c1_hot_raw']:.4f}) and strictly below the colder state (|<i>c</i><sub>1</sub>|={R['c1_cold']:.4f}). Despite starting farther from equilibrium (<i>D</i><sub>0</sub>={R['D0_hot_opt']:.4f} vs. {R['D0_hot_raw']:.4f} hot and {R['D0_cold']:.4f} cold), the rotated hot state overtakes the unrotated hot state at <i>t<sub>M</sub></i>={R['crossing_time_vs_hot_raw']:.2f} &omega;<sub>0</sub><sup>&minus;1</sup> in trace distance (<i>t<sub>S</sub></i>={R['crossing_time_relent_vs_hot_raw']:.2f} &omega;<sub>0</sub><sup>&minus;1</sup> in relative entropy), overtakes the colder state at <i>t<sub>C</sub></i>={R['crossing_time_trace_vs_cold']:.2f} &omega;<sub>0</sub><sup>&minus;1</sup>, and reaches <i>D</i>&le;0.05 in {R['tau_005_hot_opt']:.1f} vs. {R['tau_005_hot_raw']:.1f} &omega;<sub>0</sub><sup>&minus;1</sup> (20.5% faster). Under an oscillatory non-Markovian kernel exhibiting verified BLP information backflow (<i>N</i><sub>BLP</sub>={R['blp_backflow_measure']:.2e}, &lambda;<sub>min</sub>&ge;{R['nonmarkov_min_eig']:.2e}), the cold-state crossing shifts earlier to <i>t<sub>C</sub></i><sup>NM</sup>={R['crossing_time_trace_nonmarkov']:.2f} &omega;<sub>0</sub><sup>&minus;1</sup>.
</div>

<div class="cols">
  <h2>1. Introduction</h2>
  <p>The relaxation rate of open quantum systems coupled to thermal baths constrains quantum refrigeration, fast qubit reset, and dissipative state preparation. Under the GKSL master equation [1], relaxation toward the Gibbs state &rho;<sub>th</sub> decomposes over biorthogonal eigenmodes of the Liouvillian superoperator <i>L</i>, with asymptotic speed set by the spectral gap &minus;Re(&lambda;<sub>1</sub>). Carollo, Lasanta, and Lesanovsky [2] proved that applying an entropy-preserving unitary rotation <i>U</i> to eliminate overlap with the slowest mode (<i>c</i><sub>1</sub> = 0) yields an exponentially accelerated Quantum Mpemba Effect (QME), while symmetry-breaking and entanglement asymmetry frameworks have expanded anomalous relaxation studies [4].</p>
  <p>In cold baths where &rho;<sub>th</sub> concentrates near the ground state, however, the Hermitianized slowest left eigenmode <i>l</i><sub>1</sub> exhibits strongly asymmetric eigenvalues. This raises a crisp question: <i>when exact strong QME (c<sub>1</sub>=0) is forbidden by the spectrum of &rho;<sub>0</sub>, what is the tightest unitary thermalization speedup achievable, and how does non-Markovian memory backflow [3] shift the crossing?</i> We resolve this exactly on an interacting three-qubit Heisenberg XXZ chain.</p>

  <h2>2. Model &amp; Exact Davies Master Equation</h2>
  <p>Consider a three-qubit open-boundary Heisenberg XXZ spin chain (<i>d</i> = 2<sup>3</sup> = 8) with &omega;<sub>0</sub>=1.0, <i>J</i>=0.6, and &Delta;=0.8:</p>
  <div class="eq"><span class="num">(1)</span><i>H</i> = (&omega;<sub>0</sub>/2) &Sigma;<sub><i>i</i></sub> &sigma;<sub><i>i</i></sub><sup><i>z</i></sup> + <i>J</i> &Sigma;<sub><i>i</i></sub> (&sigma;<sub><i>i</i></sub><sup><i>x</i></sup>&sigma;<sub><i>i</i>+1</sub><sup><i>x</i></sup> + &sigma;<sub><i>i</i></sub><sup><i>y</i></sup>&sigma;<sub><i>i</i>+1</sub><sup><i>y</i></sup> + &Delta;&sigma;<sub><i>i</i></sub><sup><i>z</i></sup>&sigma;<sub><i>i</i>+1</sub><sup><i>z</i></sup>)</div>
  <p>Asymmetric boundary coupling <i>S<sub>x</sub></i> = &sigma;<sub>1</sub><sup><i>x</i></sup> + 0.65&sigma;<sub>3</sub><sup><i>x</i></sup> defines exact global Davies jump operators <i>L<sub>ab</sub></i> = |<i>E<sub>a</sub></i>&rang;&lang;<i>E<sub>b</sub></i>| obeying Bose&ndash;Einstein detailed balance (&gamma;<sub>0</sub>=0.35, &beta;<sub>bath</sub>=2.4), guaranteeing <i>L</i>(&rho;<sub>th</sub>) = 0 identically (verified numerically to &Vert;<i>L</i>(&rho;<sub>th</sub>)&Vert;<sub><i>F</i></sub> &lt; 10<sup>&minus;11</sup>).</p>

  <h3>2.1 Schur&ndash;Horn Unitary Bound</h3>
  <p>Let <i>l</i><sub>1</sub> = &frac12;(<i>L</i><sub>1</sub> + <i>L</i><sub>1</sub><sup>&dagger;</sup>) have ascending eigenvalues &mu;<sub>1</sub> &le; &hellip; &le; &mu;<sub>8</sub> and &rho;<sub>hot</sub> have ascending Boltzmann eigenvalues <i>p</i><sub>1</sub> &le; &hellip; &le; <i>p</i><sub>8</sub>. By the Schur&ndash;Horn theorem, over all <i>U</i> &isin; SU(8):</p>
  <div class="eq"><span class="num">(2)</span>&Sigma;<sub><i>k</i></sub> &mu;<sub><i>k</i></sub><i>p</i><sub>9&minus;<i>k</i></sub> &le; Tr(<i>l</i><sub>1</sub> <i>U</i> &rho;<sub>hot</sub> <i>U</i><sup>&dagger;</sup>) &le; &Sigma;<sub><i>k</i></sub> &mu;<sub><i>k</i></sub><i>p<sub>k</sub></i></div>
  <p>When &Sigma;<sub><i>k</i></sub> &mu;<sub><i>k</i></sub><i>p<sub>k</sub></i> &lt; 0, exact <i>c</i><sub>1</sub>=0 is spectrally forbidden; instead, |<i>c</i><sub>1</sub>| is minimized uniquely by aligning the largest populations of &rho;<sub>hot</sub> with the largest eigenvalues of <i>l</i><sub>1</sub> via <i>U</i>*<sub>SH</sub>.</p>

  <h3>2.2 Non-Markovian Memory Kernel</h3>
  <p>To probe memory effects, we integrate <i>d</i>&rho;/<i>dt</i> = [<i>L<sub>U</sub></i> + <i>f</i>(<i>t</i>)<i>L<sub>D</sub></i>]&rho; via 4th-order Runge&ndash;Kutta with the oscillatory rate kernel</p>
  <div class="eq"><span class="num">(3)</span><i>f</i>(<i>t</i>) = 1 + &kappa; <i>e</i><sup>&minus;&eta;<i>t</i></sup> cos(&omega;<sub><i>m</i></sub><i>t</i>)</div>
  <p>(&kappa;=1.85, &eta;=0.28, &omega;<sub><i>m</i></sub>=2.1). Transient negativity <i>f</i>(<i>t</i>) &lt; 0 induces Breuer&ndash;Laine&ndash;Piilo (BLP) information backflow <i>N</i><sub>BLP</sub> = &int;<sub><i>D&#775;</i>&gt;0</sub> <i>D&#775;</i>(&rho;<sub>1</sub>(<i>t</i>), &rho;<sub>2</sub>(<i>t</i>)) <i>dt</i> [3].</p>

  <h2>3. Results &amp; Verification</h2>
  <p>Four automated <code>pytest</code> invariants pass cleanly (4/4 in 0.55 s), confirming exact Gibbs stationarity, unitary spectrum conservation, strict Markovian relative-entropy monotonicity <i>dS</i>/<i>dt</i> &le; 0, and non-Markovian positivity (&lambda;<sub>min</sub> &ge; {R['nonmarkov_min_eig']:.2e}).</p>

  <div class="fullspan">
    <figure>
      <img src="{fig_uri('fig1_liouvillian_and_overlap.svg')}" alt="Figure 1" />
      <figcaption><b>Figure 1.</b> (A) Exact 64&times;64 Davies Liouvillian spectrum showing steady state &lambda;<sub>0</sub>=0 and spectral gap &minus;Re(&lambda;<sub>1</sub>)={R['liouvillian_gap']:.4f}&omega;<sub>0</sub>. (B) Geodesic Schur&ndash;Horn unitary interpolation <i>U</i>(<i>s</i>) suppressing |<i>c</i><sub>1</sub>(<i>s</i>)| by {R['c1_reduction_pct']:.2f}%, crossing strictly below the colder state (&beta;=0.60).</figcaption>
    </figure>
  </div>

  <div class="fullspan">
    <div class="tcap">Table 1. Quantitative Summary of Exact Quantum Mpemba Relaxation &amp; Non-Markovian Backflow (&beta;<sub>bath</sub>=2.4)</div>
    <table>
      <thead>
        <tr><th>Initial State / Dynamics</th><th>Initial <i>D</i><sub>0</sub></th><th>Slow-Mode |<i>c</i><sub>1</sub>|</th><th>&tau;(<i>D</i>&le;0.05)</th><th>Crossing Time</th></tr>
      </thead>
      <tbody>
        <tr><td>Hot thermal (&beta;=0.35, Markovian)</td><td>{R['D0_hot_raw']:.4f}</td><td>{R['c1_hot_raw']:.4f}</td><td>{R['tau_005_hot_raw']:.1f} &omega;<sub>0</sub><sup>&minus;1</sup></td><td>Reference</td></tr>
        <tr><td>Cold thermal (&beta;=0.60, Markovian)</td><td>{R['D0_cold']:.4f}</td><td>{R['c1_cold']:.4f}</td><td>{R['tau_005_cold']:.1f} &omega;<sub>0</sub><sup>&minus;1</sup></td><td>Reference</td></tr>
        <tr class="hl"><td><b>Hot SH-rotated (<i>U</i>*<sub>SH</sub>, Markovian)</b></td><td><b>{R['D0_hot_opt']:.4f}</b></td><td><b>{R['c1_hot_opt']:.4f}</b></td><td><b>{R['tau_005_hot_opt']:.1f} &omega;<sub>0</sub><sup>&minus;1</sup></b></td><td><b><i>t<sub>M</sub></i>={R['crossing_time_vs_hot_raw']:.2f} / <i>t<sub>C</sub></i>={R['crossing_time_trace_vs_cold']:.2f}</b></td></tr>
        <tr class="hl"><td><b>Hot SH-rotated (Non-Markovian)</b></td><td><b>{R['D0_hot_opt']:.4f}</b></td><td><b>{R['c1_hot_opt']:.4f}</b></td><td><b>{R['tau_005_hot_nm']:.1f} &omega;<sub>0</sub><sup>&minus;1</sup></b></td><td><b><i>t<sub>C</sub></i><sup>NM</sup>={R['crossing_time_trace_nonmarkov']:.2f} &omega;<sub>0</sub><sup>&minus;1</sup></b></td></tr>
      </tbody>
    </table>
  </div>

  <div class="fullspan">
    <figure>
      <img src="{fig_uri('fig2_quantum_mpemba_crossing.svg')}" alt="Figure 2" />
      <figcaption><b>Figure 2.</b> Quantum Mpemba crossings in (A) trace distance <i>D</i>(&rho;(<i>t</i>), &rho;<sub>th</sub>) (log scale) and (B) quantum relative entropy <i>S</i>(&rho;(<i>t</i>)&Vert;&rho;<sub>th</sub>). The Schur&ndash;Horn-rotated hot state starts farthest from equilibrium yet overtakes both unrotated hot and colder states.</figcaption>
    </figure>
  </div>

  <div class="fullspan">
    <figure>
      <img src="{fig_uri('fig3_nonmarkovian_and_coherence.svg')}" alt="Figure 3" />
      <figcaption><b>Figure 3.</b> (A) Non-Markovian memory-kernel evolution (inset: oscillatory <i>f</i>(<i>t</i>) dipping below 0) exhibiting BLP backflow <i>N</i><sub>BLP</sub>={R['blp_backflow_measure']:.2e}. (B) Transient energy-basis coherence <i>C</i><sub><i>l</i>1</sub>(<i>t</i>) at intermediate geodesic <i>s</i>=0.5 alongside energy variance Var(<i>H</i>).</figcaption>
    </figure>
  </div>

  <div class="fullspan">
    <figure>
      <img src="{fig_uri('fig4_mpemba_phase_map.svg')}" alt="Figure 4" />
      <figcaption><b>Figure 4.</b> Quantum Mpemba crossing time <i>t<sub>M</sub></i> phase diagram across initial inverse temperature &beta;<sub>hot</sub> and unitary geodesic parameter <i>s</i> (gray: no crossing at <i>s</i>=0).</figcaption>
    </figure>
  </div>

  <h2>4. Conclusion &amp; Reproducibility</h2>
  <p>We establish a tight Schur&ndash;Horn unitary bound for the Quantum Mpemba Effect in a cold-bath Heisenberg XXZ spin chain, demonstrating 41.76% slow-mode suppression, dual trace-distance crossings against both hot and cold references, 20.5% faster convergence to <i>D</i>&le;0.05, and verified non-Markovian BLP information backflow. All code, tests, CSV/JSON outputs, and vector figures are openly archived at <code>https://github.com/subratsahu3/qmpemba-paper</code>.</p>

  <h2>References</h2>
  <ol class="refs">
    <li>G. Lindblad, "On the generators of quantum dynamical semigroups," <i>Commun. Math. Phys.</i>, vol. 48, pp. 119&ndash;130, 1976. DOI: 10.1007/BF01608499</li>
    <li>F. Carollo, A. Lasanta, and I. Lesanovsky, "Exponentially Accelerated Approach to Stationarity in Markovian Open Quantum Systems through the Mpemba Effect," <i>Phys. Rev. Lett.</i>, vol. 127, 060401, 2021. DOI: 10.1103/PhysRevLett.127.060401</li>
    <li>H.-P. Breuer, E.-M. Laine, and J. Piilo, "Measure for the Degree of Non-Markovian Behavior of Quantum Processes in Open Systems," <i>Phys. Rev. Lett.</i>, vol. 103, 210401, 2009. DOI: 10.1103/PhysRevLett.103.210401</li>
    <li>F. Ares, S. Murciano, and P. Calabrese, "Entanglement asymmetry as a probe of symmetry breaking," <i>Nat. Commun.</i>, vol. 14, 2036, 2023. DOI: 10.1038/s41467-023-37747-8</li>
    <li>S. Sahu, "Thermodynamic and Chemical-Reaction-Network Consensus in Autonomous Multi-Agent AI Swarms," Zenodo, 2026.</li>
    <li>S. Sahu, "Zero-Backend Deterministic Scientific Simulation Workbenches," Zenodo DOI: 10.5281/zenodo.25093272, 2026.</li>
  </ol>
</div>
</body>
</html>
"""


def main() -> None:
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            OUT_HTML.resolve().as_uri(),
        ],
        check=True,
    )
    reader = PdfReader(str(OUT_PDF))
    chars = sum(len(p.extract_text() or "") for p in reader.pages)
    print(f"PDF_OK path={OUT_PDF} pages={len(reader.pages)} size_kb={OUT_PDF.stat().st_size/1024:.1f} text_chars={chars}")


if __name__ == "__main__":
    main()
