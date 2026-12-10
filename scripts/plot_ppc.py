"""Posterior predictive checks of the spectra pages: docs/spectra/<target>_ppc.png.

Same draws as the paper's figure 1 (plot_spectra.py of the campaign): nessai posterior samples, 100 simulated
spectra, but a wider figure with its legend. Run it from anywhere in the bsixsa conda env (XSPEC + bsixsa).
"""
import os
import runpy
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import xspec
from bsixsa import Nessai, Solver
from bsixsa.priors import loguniform, norm, uniform

# shortcut: reads the campaign folder of the BXA repo, point it here once the data live in this repo
CAMPAIGN = Path.home() / "PycharmProjects/BXA/_projects/article/_SPECIAL_ISSUE_FINAL"
OUT = Path(__file__).resolve().parents[1] / "docs" / "spectra"
N_LINES = 9
rng = np.random.default_rng(0)
np.random.seed(0)  # Poisson noise of the simulated spectra


class Samples:
    """Posterior samples as a distribution `Solver.sample_parameters` can draw from."""

    def __init__(self, samples):
        self.samples = np.asarray(samples)

    def sample(self, shape):
        return self.samples[rng.choice(len(self.samples), shape[0])]


def plot(prior, samples, name, legend):
    with tempfile.TemporaryDirectory() as tmp:
        solver = Solver(prior, outputfiles_basename=tmp, overwrite=True, backend=Nessai())
        assert samples.shape[1] == len(solver.parameter_names)
        solver.distributions["posterior"] = Samples(samples)
        fig = solver.plot_predictive_coverage(
            "posterior", figsize=(9, 5), y_lim=(1e1, 1e6), min_counts=50, plot_components=True, legend=legend
        )
    fig.axes[1].set_xlim(0.5, 10.0)
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight", facecolor="white")


for target, legend in [("perseus", True), ("tycho", True)]:
    chains = pd.read_csv(CAMPAIGN / f"posterior_samples_{target}.csv")
    chains = chains[chains["backend"] == "nessai"].drop(columns=["backend", "run_id", "posterior_stat"])
    prior = runpy.run_path(str(CAMPAIGN / target / "load_data.py"))["load_data"]()
    plot(prior, chains.to_numpy(), f"{target}_ppc.png", legend)

# Same XSPEC setup and prior as emission_lines/benchmark_lines.py
os.chdir(CAMPAIGN / "emission_lines")
xspec.AllData.clear()
xspec.AllModels.clear()
xspec.Xset.chatter = 0
xspec.Fit.statMethod = "cstat"
xspec.Fit.bayes = "off"
xspec.Xset.xsect = "vern"
xspec.Xset.abund = "wilm"
spectrum = xspec.Spectrum(
    f"opt_spectrum_with_{N_LINES}_lines.pha",
    respFile="new_athena_xifu_mar_v2_4eV_gaussian.rmf",
    arfFile="new_athena_xifu_mar_v2_no_filter.arf",
)
spectrum.background = None
xspec.AllData.ignore("bad")
spectrum.ignore("0.0-0.5 10.0-**")
xspec.Model("tbabs*(powerlaw + bbodyrad" + " + gauss" * N_LINES + ")")

energies = np.geomspace(0.6, 8.0, N_LINES)
edges = np.concatenate([[0.5], np.sqrt(energies[1:] * energies[:-1]), [10.0]])
prior = [
    ("TBabs_1", "nH", uniform(0, 1)),
    ("powerlaw_2", "PhoIndex", uniform(0, 5)),
    ("powerlaw_2", "norm", loguniform(1e-5, 1e-2)),
    ("bbodyrad_3", "kT", uniform(0, 5)),
    ("bbodyrad_3", "norm", loguniform(1e-2, 1e0)),
]
for i in range(N_LINES):
    prior.append((f"gaussian_{i + 4}", "LineE", norm(energies[i], 0.2, edges[i], edges[i + 1])))
    prior.append((f"gaussian_{i + 4}", "Sigma", loguniform(1e-3, 1e-1)))
    prior.append((f"gaussian_{i + 4}", "norm", loguniform(1e-6, 1e-4)))

samples = np.load(CAMPAIGN / f"benchmark_result/emission_lines/samples/nessai_{N_LINES:02d}lines_9.npy")
# 11 components: a legend would hide the spectrum, the page names them instead
plot(prior, samples, "emission_lines_ppc.png", False)
