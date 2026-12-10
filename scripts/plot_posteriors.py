"""Posterior figures of the spectra pages, in docs/spectra/.

Perseus and Tycho: the corner plots of the paper (plot_posteriors.py of the campaign), from
posterior_samples_<target>.csv, all runs of each sampler pooled. Emission lines: no samples were kept for NUTS, so the
figures compare the posterior mean and standard deviation recorded by each run, one figure per number of lines
(docs/spectra/emission_lines_posteriors_<NN>.png). Run it in the bsixsa conda env (chainconsumer, LaTeX).
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from chainconsumer import Chain, ChainConsumer, PlotConfig, Truth

# shortcut: reads the campaign folder of the BXA repo, point it here once the data live in this repo
CAMPAIGN = Path.home() / "PycharmProjects/BXA/_projects/article/_SPECIAL_ISSUE_FINAL"
OUT = Path(__file__).resolve().parents[1] / "docs" / "spectra"

plt.rc("text.latex", preamble=r"\usepackage{amsmath}\usepackage[T1]{fontenc}\usepackage{lmodern}")
plt.rcParams.update({"text.usetex": True, "font.family": "serif"})

BACKENDS = {"nautilus": "nautilus", "nessai": "nessai", "ultranest": "ultranest", "sixsa": "SIXSA"}
COLORS = ["#ea7eb2", "#ffd066", "#a3bcff", "#ae9ef6"]

TRUTH = {
    "perseus": {
        "TBabs_1_nH": 0.14,
        "bvapec_2_kT": 4.5,
        "bvapec_2_Si": 0.5,
        "bvapec_2_S": 0.6,
        "bvapec_2_Ar": 0.6,
        "bvapec_2_Ca": 0.6,
        "bvapec_2_Fe": 0.48,
        "bvapec_2_Ni": 0.3,
        "bvapec_2_Redshift": 0.01721,
        "bvapec_2_Velocity": 140,
        "bvapec_2_norm": 0.00020379205908131753,
    },
    "tycho": {
        "TBabs_1_nH": 0.7,
        "bvnei_2_kT": 1.5,
        "bvnei_2_Mg": 50,
        "bvnei_2_S": 700,
        "bvnei_2_Ar": 700,
        "bvnei_2_Ca": 1500,
        "bvnei_2_Tau": 5e10,
        "bvnei_2_Redshift": 0.005,
        "bvnei_2_Velocity": 3000,
        "bvnei_2_norm": 1.76e-6,
        "bvnei_3_kT": 9,
        "bvnei_3_Fe": 1000,
        "bvnei_3_Tau": 1e10,
        "bvnei_3_norm": 1.76e-7,
        "powerlaw_4_PhoIndex": 2.9,
        "powerlaw_4_norm": 8.8e-5,
    },
}

LABELS = {
    "perseus": {
        "TBabs_1_nH": "$N_H$",
        "bvapec_2_kT": "$kT$",
        "bvapec_2_Si": "Si",
        "bvapec_2_S": "S",
        "bvapec_2_Ar": "Ar",
        "bvapec_2_Ca": "Ca",
        "bvapec_2_Fe": "Fe",
        "bvapec_2_Ni": "Ni",
        "bvapec_2_Redshift": "$z$",
        "bvapec_2_Velocity": r"$v_{\text{turb}}$",
        "bvapec_2_norm": "norm",
        "posterior_stat": r"$-2 \log \mathcal{P}$",
    },
    "tycho": {
        "TBabs_1_nH": "$N_H$",
        "bvnei_2_kT": "$kT_1$",
        "bvnei_2_Mg": "Mg",
        "bvnei_2_S": "S",
        "bvnei_2_Ar": "Ar",
        "bvnei_2_Ca": "Ca",
        "bvnei_2_Tau": r"$\tau_1$",
        "bvnei_2_Redshift": "$z$",
        "bvnei_2_Velocity": r"$v$",
        "bvnei_2_norm": r"norm$_{\texttt{nei}_1}$",
        "bvnei_3_kT": "$kT_2$",
        "bvnei_3_Fe": "Fe",
        "bvnei_3_Tau": r"$\tau_2$",
        "bvnei_3_norm": r"norm$_{\texttt{nei}_2}$",
        "powerlaw_4_PhoIndex": r"$\Gamma$",
        "powerlaw_4_norm": r"norm$_{\texttt{pl}}$",
        "posterior_stat": r"$-2 \log \mathcal{P}$",
    },
}

for target in ["perseus", "tycho"]:
    samples = pd.read_csv(CAMPAIGN / f"posterior_samples_{target}.csv")
    cc = ChainConsumer()
    for (backend, name), color in zip(BACKENDS.items(), COLORS):
        cc.add_chain(
            Chain(
                samples=samples[samples["backend"] == backend].drop(columns=["backend", "run_id"]),
                name=name,
                color=color,
                plot_cloud=True,
                num_cloud=300,
                shade=False,
                bar_shade=False,
                linewidth=4.0,
                kde=True,
            )
        )
    cc.add_truth(Truth(location=TRUTH[target]))
    cc.set_plot_config(PlotConfig(labels=LABELS[target], usetex=True, label_font_size=22, tick_font_size=15))
    fig = cc.plotter.plot(figsize="page")
    fig.align_xlabels()
    fig.align_ylabels()
    # The page column is ~800 px wide: 50 dpi keeps the 17-row Tycho corner near 1600 px and the page light
    fig.savefig(OUT / f"{target}_posteriors.png", dpi=50, bbox_inches="tight", facecolor="white")
    plt.close(fig)

# Emission lines: posterior mean and std of the 5 runs of each method (benchmark_lines.py records), for each number of
# lines with a NUTS run; the nested samplers and SIXSA ran up to 12 lines
engines = {"nautilus": ("nautilus", "#ea7eb2"), "nessai": ("nessai", "#ffd066"), "sixsa-khat": ("SIXSA", "#ae9ef6"),
           "jaxspec-nuts": ("NUTS", "#7fc8a9"), "jaxspec-vi": ("VI", "#6fa8dc")}
for n_lines in [0, 6, 12, 18, 24, 30]:
    energies = np.geomspace(0.6, 8.0, n_lines)
    truth = np.concatenate([[0.1, 2.0, 3e-4, 0.75, 0.2], np.column_stack([energies, 0.01 * energies, np.full(n_lines, 1e-5)]).ravel()])
    names = ["TBabs_1_nH", "powerlaw_2_PhoIndex", "powerlaw_2_norm", "bbodyrad_3_kT", "bbodyrad_3_norm"]
    jaxspec_names = ["spectrum.tbabs_1.nh", "spectrum.powerlaw_1.alpha", "spectrum.powerlaw_1.norm",
                     "spectrum.blackbodyrad_1.kT", "spectrum.blackbodyrad_1.norm"]
    labels = [r"$N_H$", r"$\Gamma$", r"norm$_{\texttt{pl}}$", r"$kT$", r"norm$_{\texttt{bb}}$"]
    for i in range(n_lines):
        names += [f"gaussian_{i + 4}_LineE", f"gaussian_{i + 4}_Sigma", f"gaussian_{i + 4}_norm"]
        jaxspec_names += [f"spectrum.gauss_{i + 1}.El", f"spectrum.gauss_{i + 1}.sigma", f"spectrum.gauss_{i + 1}.norm"]
        labels += [f"$E_{{{i + 1}}}$", rf"$\sigma_{{{i + 1}}}$", f"norm$_{{{i + 1}}}$"]

    pooled = {}
    for engine in engines:
        paths = sorted(CAMPAIGN.glob(f"benchmark_result/emission_lines/{engine}_{n_lines:02d}lines_*.json"))
        if not paths:
            continue
        runs = [json.loads(path.read_text()) for path in paths]
        keys = jaxspec_names if engine.startswith("jaxspec") else names
        stats = np.array([[run["posterior"][key] for key in keys] for run in runs if run["status"] == "ok"])
        assert len(stats) == 5 and np.isfinite(stats).all(), (engine, n_lines)
        means, stds = stats[..., 0], stats[..., 1]
        # The runs pooled as an equal-weight mixture
        pooled[engine] = means.mean(0), np.sqrt((stds**2).mean(0) + means.var(0))

    reference_std = pooled["jaxspec-nuts"][1]
    fig, ax = plt.subplots(figsize=(5, 1.5 + 0.33 * len(names)))
    for k, engine in enumerate(pooled):
        name, color = engines[engine]
        mean, std = pooled[engine]
        y = np.arange(len(names)) + 0.15 * (k - (len(pooled) - 1) / 2)
        ax.errorbar((mean - truth) / reference_std, y, xerr=std / reference_std, fmt="o", ms=4, color=color, label=name)
    ax.axvline(0, color="black", linestyle="--", linewidth=1)
    ax.set_yticks(np.arange(len(names)), labels)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlabel(r"(posterior mean $-$ truth) / $\sigma_{\text{NUTS}}$")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=len(pooled), frameon=False)
    fig.savefig(OUT / f"emission_lines_posteriors_{n_lines:02d}.png", dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(fig)
