# Perseus-like cluster

An absorbed, single-temperature collisional plasma with free abundances, redshift and turbulent
velocity (`tbabs*bvapec`, 11 free parameters). The parameter values are motivated by the XRISM
observations of the core of the Perseus cluster
([XRISM Collaboration 2026](https://doi.org/10.1038/s41586-025-10017-x)). Exposure 100 ks,
34k counts in the 0.5–10 keV band.

![Posterior predictive check of the Perseus-like spectrum](perseus_ppc.png)

## Priors

| Component | Parameter | Unit | Truth | Prior |
|---|---|---|---|---|
| `tbabs` | $n_\mathrm{H}$ | $10^{22}\,\mathrm{cm^{-2}}$ | $0.14$ | $\mathcal{U}(0, 1)$ |
| `bvapec` | $kT$ | $\mathrm{keV}$ | $4.5$ | $\mathcal{U}(3, 6)$ |
| `bvapec` | Si | solar | $0.5$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | S | solar | $0.6$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | Ar | solar | $0.6$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | Ca | solar | $0.6$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | Fe | solar | $0.48$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | Ni | solar | $0.3$ | $\mathcal{U}(0, 3)$ |
| `bvapec` | $z$ |  | $0.01721$ | $\mathcal{U}(0.01, 0.03)$ |
| `bvapec` | $v_\mathrm{turb}$ | $\mathrm{km\,s^{-1}}$ | $140$ | $\mathcal{U}(0, 300)$ |
| `bvapec` | norm |  | $2.038 \times 10^{-4}$ | $\log\mathcal{U}(10^{-5}, 10^{-2})$ |

The other abundances are frozen at 1.

## Loading with PyXspec and bsixsa

The spectrum and responses come from the [`data`](https://github.com/renecotyfanboy/XraySpectroBenchmark/tree/main/data) folder of the repository:
[`opt_perseus_fakeit.pha`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_perseus_fakeit.pha), [`new_athena_xifu_mar_v2_4eV_gaussian.rmf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_4eV_gaussian.rmf) and
[`new_athena_xifu_mar_v2_no_filter.arf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_no_filter.arf).

The spectrum is loaded with the true model, and the priors are written as
[bsixsa](https://bsixsa.rtfd.io/) entries, to pass to `bsixsa.Solver`.

```python
import xspec
from bsixsa.priors import loguniform, uniform

xspec.Xset.abund = "wilm"
xspec.Xset.xsect = "vern"
xspec.Xset.addModelString("APECROOT", "3.1.3")
xspec.Fit.statMethod = "cstat"

spectrum = xspec.Spectrum(
    "opt_perseus_fakeit.pha",
    respFile="new_athena_xifu_mar_v2_4eV_gaussian.rmf",
    arfFile="new_athena_xifu_mar_v2_no_filter.arf",
)
xspec.AllData.ignore("bad")
spectrum.ignore("0.0-0.5 10.0-**")

model = xspec.Model("tbabs*bvapec")
model.setPars({
    1: 0.14,  # nH
    2: 4.5,  # kT
    10: 0.5,  # Si
    11: 0.6,  # S
    12: 0.6,  # Ar
    13: 0.6,  # Ca
    14: 0.48,  # Fe
    15: 0.3,  # Ni
    16: 0.01721,  # Redshift
    17: 140,  # Velocity
    18: 2.0379205908131753e-4,  # norm
})

prior = [
    ("TBabs", "nH", uniform(0, 1)),
    ("bvapec", "kT", uniform(3, 6)),
    ("bvapec", "Si", uniform(0, 3)),
    ("bvapec", "S", uniform(0, 3)),
    ("bvapec", "Ar", uniform(0, 3)),
    ("bvapec", "Ca", uniform(0, 3)),
    ("bvapec", "Fe", uniform(0, 3)),
    ("bvapec", "Ni", uniform(0, 3)),
    ("bvapec", "Redshift", uniform(0.01, 0.03)),
    ("bvapec", "Velocity", uniform(0, 300)),
    ("bvapec", "norm", loguniform(1e-5, 1e-2)),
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
        backend=Ultranest(num_live_points=1_000, use_step_sampler=True),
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

The samples of all the runs of each sampler are pooled (ten runs each). The dashed lines show the
truth, and the last row $-2\log$ of the posterior density of the samples.

![Posterior distributions of each sampler for the Perseus-like spectrum](perseus_posteriors.png)

## Comparison

| Method | $N_\mathrm{calls}$ | $\log\mathcal{Z}$ | Error on $\log\mathcal{Z}$ |
|---|---|---|---|
| nautilus | $279\text{k} \pm 0.6\text{k}$ | $-1139.443 \pm 0.006$ | $0.01 \pm 1 \times 10^{-5}$ |
| nessai | $339\text{k} \pm 7\text{k}$ | $-1139.441 \pm 0.005$ | $0.0065 \pm 0.002$ |
| UltraNest | $4.1\text{M} \pm 18\text{k}$ | $-1139.48 \pm 0.13$ | $0.29 \pm 0.06$ |
| SIXSA | $57\text{k} \pm 17\text{k}$ | $-1139.438 \pm 0.015$ | $0.014 \pm 0.004$ |

Mean over the ten runs of each sampler of the number of likelihood evaluations, of $\log\mathcal{Z}$ and of the
error each sampler reports on it, ± the run-to-run standard deviation.
