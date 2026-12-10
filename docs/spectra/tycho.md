# Tycho-like supernova remnant

Two absorbed non-equilibrium ionisation plasmas and a power law
(`tbabs*(bvnei+bvnei+powerlaw)`, 16 free parameters): a first plasma for the intermediate-mass
elements, a hotter second one for iron, and the synchrotron continuum. The parameter values follow
the mapping of the Tycho ejecta by [Godinaud et al. (2025)](https://doi.org/10.1051/0004-6361/202450518).
The redshift and velocity broadening of the second plasma are linked to those of the first.
Exposure 50 ks, 40k counts in the 0.5–10 keV band.

![Posterior predictive check of the Tycho-like spectrum](tycho_ppc.png)

## Priors

| Component | Parameter | Unit | Truth | Prior |
|---|---|---|---|---|
| `tbabs` | $n_\mathrm{H}$ | $10^{22}\,\mathrm{cm^{-2}}$ | $0.7$ | $\mathcal{U}(0.4, 1)$ |
| `bvnei`${}_1$ | $kT$ | $\mathrm{keV}$ | $1.5$ | $\mathcal{U}(0.5, 14)$ |
| `bvnei`${}_1$ | Mg | solar | $50$ | $\log\mathcal{U}(1, 500)$ |
| `bvnei`${}_1$ | Si | solar | $1000$ | frozen |
| `bvnei`${}_1$ | S | solar | $700$ | $\log\mathcal{U}(50, 2000)$ |
| `bvnei`${}_1$ | Ar | solar | $700$ | $\log\mathcal{U}(50, 2000)$ |
| `bvnei`${}_1$ | Ca | solar | $1500$ | $\log\mathcal{U}(50, 2000)$ |
| `bvnei`${}_1$ | $\tau$ | $\mathrm{s\,cm^{-3}}$ | $5 \times 10^{10}$ | $\log\mathcal{U}(3 \times 10^{9}, 2 \times 10^{11})$ |
| `bvnei`${}_1$ | $z$ |  | $0.005$ | $\mathcal{U}(-0.01, 0.01)$ |
| `bvnei`${}_1$ | $v$ | $\mathrm{km\,s^{-1}}$ | $3000$ | $\mathcal{U}(500, 5000)$ |
| `bvnei`${}_1$ | norm |  | $1.76 \times 10^{-6}$ | $\log\mathcal{U}(3 \times 10^{-7}, 10^{-5})$ |
| `bvnei`${}_2$ | $kT$ | $\mathrm{keV}$ | $9$ | $\mathcal{U}(2, 14)$ |
| `bvnei`${}_2$ | Fe | solar | $1000$ | $\mathcal{U}(10, 2000)$ |
| `bvnei`${}_2$ | $\tau$ | $\mathrm{s\,cm^{-3}}$ | $10^{10}$ | $\log\mathcal{U}(3 \times 10^{9}, 2 \times 10^{11})$ |
| `bvnei`${}_2$ | $z$ |  | $0.005$ | linked to `bvnei`${}_1$ |
| `bvnei`${}_2$ | $v$ | $\mathrm{km\,s^{-1}}$ | $3000$ | linked to `bvnei`${}_1$ |
| `bvnei`${}_2$ | norm |  | $1.76 \times 10^{-7}$ | $\log\mathcal{U}(3 \times 10^{-8}, 10^{-6})$ |
| `powerlaw` | $\Gamma$ |  | $2.9$ | $\mathcal{U}(2, 3)$ |
| `powerlaw` | norm |  | $8.8 \times 10^{-5}$ | $\log\mathcal{U}(10^{-6}, 10^{-3})$ |

The other abundances are frozen at 1.

## Loading with PyXspec and bsixsa

The spectrum and responses come from the [`data`](https://github.com/renecotyfanboy/XraySpectroBenchmark/tree/main/data) folder of the repository:
[`opt_tycho_fakeit.pha`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_tycho_fakeit.pha), [`new_athena_xifu_mar_v2_4eV_gaussian.rmf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_4eV_gaussian.rmf) and
[`new_athena_xifu_mar_v2_no_filter.arf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_no_filter.arf).

The spectrum is loaded with the true model, and the priors are written as
[bsixsa](https://bsixsa.rtfd.io/) entries, to pass to `bsixsa.Solver`.

```python
import xspec
from bsixsa.priors import loguniform, uniform

xspec.Xset.abund = "wilm"
xspec.Xset.xsect = "vern"
xspec.Xset.addModelString("APECROOT", "3.1.3")
xspec.Xset.addModelString("NEIAPECROOT", "3.1.3")
xspec.Fit.statMethod = "cstat"

spectrum = xspec.Spectrum(
    "opt_tycho_fakeit.pha",
    respFile="new_athena_xifu_mar_v2_4eV_gaussian.rmf",
    arfFile="new_athena_xifu_mar_v2_no_filter.arf",
)
xspec.AllData.ignore("bad")
spectrum.ignore("0.0-0.5 10.0-**")

model = xspec.Model("tbabs*(bvnei + bvnei + powerlaw)")
model.setPars({
    1: 0.7,  # nH
    2: 1.5,  # kT
    9: 50,  # Mg
    10: 1000,  # Si
    11: 700,  # S
    12: 700,  # Ar
    13: 1500,  # Ca
    16: 5e10,  # Tau
    17: 0.005,  # Redshift
    18: 3000,  # Velocity
    19: 1.76e-6,  # norm
    20: 9,  # kT
    32: 1000,  # Fe
    34: 1e10,  # Tau
    37: 1.76e-7,  # norm
    38: 2.9,  # PhoIndex
    39: 8.8e-5,  # norm
})
model.bvnei_3.Redshift.link = model.bvnei.Redshift
model.bvnei_3.Velocity.link = model.bvnei.Velocity

prior = [
    ("TBabs", "nH", uniform(0.4, 1)),
    ("bvnei", "kT", uniform(0.5, 14)),
    ("bvnei", "Mg", loguniform(1, 500)),
    ("bvnei", "S", loguniform(50, 2000)),
    ("bvnei", "Ar", loguniform(50, 2000)),
    ("bvnei", "Ca", loguniform(50, 2000)),
    ("bvnei", "Tau", loguniform(3e9, 2e11)),
    ("bvnei", "Redshift", uniform(-0.01, 0.01)),
    ("bvnei", "Velocity", uniform(500, 5000)),
    ("bvnei", "norm", loguniform(3e-7, 1e-5)),
    ("bvnei_3", "kT", uniform(2, 14)),
    ("bvnei_3", "Fe", uniform(10, 2000)),
    ("bvnei_3", "Tau", loguniform(3e9, 2e11)),
    ("bvnei_3", "norm", loguniform(3e-8, 1e-6)),
    ("powerlaw", "PhoIndex", uniform(2, 3)),
    ("powerlaw", "norm", loguniform(1e-6, 1e-3)),
]
```

## Fitting with bsixsa

=== "Levenberg-Marquardt"

    ```python
    from bsixsa import LevenbergMarquardt, Solver

    solver = Solver(
        prior,
        outputfiles_basename="lm",
        n_jobs=1,
        backend=LevenbergMarquardt(
            init_from_prior=True,
            engine_kwargs={"gtol": 1e-12, "ftol": 1e-12, "xtol": 1e-12, "diff_step": 1e-2},
        ),
    )
    result = solver.run()
    ```

=== "nautilus"

    ```python
    from bsixsa import Nautilus, Solver

    solver = Solver(prior, outputfiles_basename="nautilus", backend=Nautilus(num_live_points=5_000))
    result = solver.run()
    ```

=== "nessai"

    ```python
    from bsixsa import Nessai, Solver

    solver = Solver(prior, outputfiles_basename="nessai", backend=Nessai(num_live_points=5_000))
    result = solver.run()
    ```

=== "UltraNest"

    ```python
    from bsixsa import Solver, Ultranest

    solver = Solver(
        prior,
        outputfiles_basename="ultranest",
        backend=Ultranest(num_live_points=1_000, use_step_sampler=True, nsteps=64),
    )
    result = solver.run()
    ```

=== "SIXSA"

    ```python
    from bsixsa import SIXSA, Solver

    solver = Solver(prior, outputfiles_basename="sixsa", backend=SIXSA())
    result = solver.run()
    ```

`result.posterior_samples` holds the posterior samples, and `result.log_Z` and `result.log_Z_err`
the evidence and its error. The Levenberg-Marquardt fit gives the best fit in `result.best_fit`. The
XSPEC fits of the paper use XSPEC's own `fit`, not bsixsa.

## Posteriors

The samples of all the runs of each sampler are pooled (ten runs each, four for UltraNest). The dashed lines show the
truth, and the last row $-2\log$ of the posterior density of the samples.

![Posterior distributions of each sampler for the Tycho-like spectrum](tycho_posteriors.png)

## Comparison

| Method | $N_\mathrm{calls}$ | $\log\mathcal{Z}$ | Error on $\log\mathcal{Z}$ |
|---|---|---|---|
| nautilus | $765\text{k} \pm 30\text{k}$ | $-872.862 \pm 0.008$ | $0.01 \pm 5 \times 10^{-6}$ |
| nessai | $562\text{k} \pm 7\text{k}$ | $-872.881 \pm 0.017$ | $0.0099 \pm 0.004$ |
| UltraNest | $26.1\text{M} \pm 91\text{k}$ | $-872.6 \pm 0.2$ | $0.36 \pm 0.06$ |
| SIXSA | $133\text{k} \pm 9\text{k}$ | $-872.86 \pm 0.02$ | $0.03 \pm 0.004$ |

Mean over the runs of each sampler (ten, four for UltraNest) of the number of likelihood
evaluations, of $\log\mathcal{Z}$ and of the error each sampler reports on it, ± the run-to-run standard
deviation.
