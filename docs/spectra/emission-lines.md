# Emission lines

A purely synthetic spectrum to test how the methods scale with the number of parameters: an
absorbed power law and blackbody continuum with $N$ Gaussian emission lines
(`tbabs*(powerlaw+bbodyrad+N×gauss)`), whose energy, width and normalisation are all free. There is
one spectrum for each $N = 0, 3, 6, \dots, 30$, i.e. $d = 5 + 3N = 5$ to $95$ free parameters. Exposure
25 ks, 66k ($N = 0$) to 90k ($N = 30$) counts in the 0.5–10 keV band.

The true line energies are logarithmically spaced between 0.6 and 8 keV:

$$
E_i = 0.6 \times \left(\frac{8}{0.6}\right)^{(i - 1)/(N - 1)}\ \mathrm{keV}, \quad i = 1, \dots, N.
$$

![Posterior predictive check of the emission-line spectrum with 9 lines](emission_lines_ppc.png)

## Priors

| Component | Parameter | Unit | Truth | Prior |
|---|---|---|---|---|
| `tbabs` | $n_\mathrm{H}$ | $10^{22}\,\mathrm{cm^{-2}}$ | $0.1$ | $\mathcal{U}(0, 1)$ |
| `powerlaw` | $\Gamma$ |  | $2$ | $\mathcal{U}(0, 5)$ |
| `powerlaw` | norm |  | $3 \times 10^{-4}$ | $\log\mathcal{U}(10^{-5}, 10^{-2})$ |
| `bbodyrad` | $kT$ | $\mathrm{keV}$ | $0.75$ | $\mathcal{U}(0, 5)$ |
| `bbodyrad` | norm |  | $0.2$ | $\log\mathcal{U}(10^{-2}, 1)$ |
| `gauss`${}_i$ | $E_i$ | $\mathrm{keV}$ | $E_i$ | $\mathcal{N}(E_i, 0.2)$ truncated to $[e_{i-1/2}, e_{i+1/2}]$ |
| `gauss`${}_i$ | $\sigma_i$ | $\mathrm{keV}$ | $0.01\,E_i$ | $\log\mathcal{U}(10^{-3}, 10^{-1})$ |
| `gauss`${}_i$ | $\mathrm{norm}_i$ |  | $10^{-5}$ | $\log\mathcal{U}(10^{-6}, 10^{-4})$ |

The prior on each line energy is a normal distribution of standard deviation 0.2 keV, truncated
between the geometric means of the neighbouring true energies, $e_{i+1/2} = \sqrt{E_i E_{i+1}}$,
with $e_{1/2} = 0.5$ keV and $e_{N+1/2} = 10$ keV. This keeps each line in its own
interval and prevents label switching between lines.

## Loading

The spectra and responses come from the [`data`](https://github.com/renecotyfanboy/XraySpectroBenchmark/tree/main/data) folder of the repository:
`opt_spectrum_with_<N>_lines.pha` for $N =$ [0](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_0_lines.pha), [3](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_3_lines.pha), [6](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_6_lines.pha), [9](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_9_lines.pha), [12](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_12_lines.pha), [15](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_15_lines.pha), [18](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_18_lines.pha), [21](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_21_lines.pha), [24](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_24_lines.pha), [27](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_27_lines.pha), [30](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/opt_spectrum_with_30_lines.pha),
[`new_athena_xifu_mar_v2_4eV_gaussian.rmf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_4eV_gaussian.rmf) and [`new_athena_xifu_mar_v2_no_filter.arf`](https://github.com/renecotyfanboy/XraySpectroBenchmark/raw/main/data/new_athena_xifu_mar_v2_no_filter.arf).

=== "PyXspec and bsixsa"

    The spectrum with `N_LINES` lines is loaded with the true model, and the priors are written as
    [bsixsa](https://bsixsa.rtfd.io/) entries, to pass to `bsixsa.Solver`.

    ```python
    import numpy as np
    import xspec
    from bsixsa.priors import loguniform, norm, uniform

    N_LINES = 9

    xspec.Xset.abund = "wilm"
    xspec.Xset.xsect = "vern"
    xspec.Fit.statMethod = "cstat"

    spectrum = xspec.Spectrum(
        f"opt_spectrum_with_{N_LINES}_lines.pha",
        respFile="new_athena_xifu_mar_v2_4eV_gaussian.rmf",
        arfFile="new_athena_xifu_mar_v2_no_filter.arf",
    )
    xspec.AllData.ignore("bad")
    spectrum.ignore("0.0-0.5 10.0-**")

    energies = np.geomspace(0.6, 8.0, N_LINES)
    edges = np.concatenate([[0.5], np.sqrt(energies[1:] * energies[:-1]), [10.0]])

    model = xspec.Model("tbabs*(powerlaw + bbodyrad" + " + gauss" * N_LINES + ")")
    truth = {1: 0.1, 2: 2.0, 3: 3e-4, 4: 0.75, 5: 0.2}
    for i, energy in enumerate(energies):
        truth |= {6 + 3 * i: energy, 7 + 3 * i: 0.01 * energy, 8 + 3 * i: 1e-5}
    model.setPars(truth)

    prior = [
        ("TBabs", "nH", uniform(0, 1)),
        ("powerlaw", "PhoIndex", uniform(0, 5)),
        ("powerlaw", "norm", loguniform(1e-5, 1e-2)),
        ("bbodyrad", "kT", uniform(0, 5)),
        ("bbodyrad", "norm", loguniform(1e-2, 1e0)),
    ]
    for i in range(N_LINES):
        prior.append((f"gaussian_{i + 4}", "LineE", norm(energies[i], 0.2, edges[i], edges[i + 1])))
        prior.append((f"gaussian_{i + 4}", "Sigma", loguniform(1e-3, 1e-1)))
        prior.append((f"gaussian_{i + 4}", "norm", loguniform(1e-6, 1e-4)))
    ```

    The $i$-th line is the component `gaussian_<i + 4>`, its position in the model expression.

=== "jaxspec"

    The same spectrum, model and priors with [jaxspec](https://jaxspec.readthedocs.io/), whose priors
    are numpyro distributions.

    ```python
    import numpyro

    numpyro.enable_x64()
    numpyro.set_host_device_count(4)  # one CPU device per NUTS chain, set before jax starts

    import numpy as np
    import numpyro.distributions as dist
    from jaxspec.data import ObsConfiguration
    from jaxspec.data.instrument import Instrument
    from jaxspec.data.observation import Observation
    from jaxspec.model.additive import Blackbodyrad, Gauss, Powerlaw
    from jaxspec.model.multiplicative import Tbabs

    N_LINES = 9

    obs_conf = ObsConfiguration.from_instrument(
        instrument=Instrument.from_ogip_file(
            rmf_path="new_athena_xifu_mar_v2_4eV_gaussian.rmf",
            arf_path="new_athena_xifu_mar_v2_no_filter.arf",
        ),
        observation=Observation.from_pha_file(pha_path=f"opt_spectrum_with_{N_LINES}_lines.pha"),
        low_energy=0.5,
        high_energy=10.0,
    )

    energies = np.geomspace(0.6, 8.0, N_LINES)
    edges = np.concatenate([[0.5], np.sqrt(energies[1:] * energies[:-1]), [10.0]])

    model = Powerlaw() + Blackbodyrad()
    for _ in range(N_LINES):
        model += Gauss()
    model *= Tbabs()

    prior = {
        "spectrum.tbabs_1.nh": dist.Uniform(0, 1),
        "spectrum.powerlaw_1.alpha": dist.Uniform(0, 5),
        "spectrum.powerlaw_1.norm": dist.LogUniform(1e-5, 1e-2),
        "spectrum.blackbodyrad_1.kT": dist.Uniform(0, 5),
        "spectrum.blackbodyrad_1.norm": dist.LogUniform(1e-2, 1e0),
    }
    for i in range(N_LINES):
        prior[f"spectrum.gauss_{i + 1}.El"] = dist.TruncatedNormal(
            energies[i], 0.2, low=edges[i], high=edges[i + 1]
        )
        prior[f"spectrum.gauss_{i + 1}.sigma"] = dist.LogUniform(1e-3, 1e-1)
        prior[f"spectrum.gauss_{i + 1}.norm"] = dist.LogUniform(1e-6, 1e-4)
    ```

    The $i$-th line is the component `gauss_<i>`.

## Fitting

The fits of the paper, five times for each number of lines: nautilus, nessai and SIXSA after the
PyXspec loading, NUTS and VI after the jaxspec one.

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

=== "SIXSA"

    ```python
    from bsixsa import SIXSA, ScoreCompressorConfig, Solver

    solver = Solver(
        prior,
        outputfiles_basename="sixsa",
        backend=SIXSA(compressor=ScoreCompressorConfig(recentre=True)),
    )
    result = solver.run()
    ```

=== "NUTS"

    ```python
    from jaxspec.fit import MCMCFitter
    from numpyro.infer import init_to_median

    fitter = MCMCFitter(model, prior, obs_conf, sparsify_matrix=True)
    result = fitter.fit(
        num_chains=4,
        num_warmup=1000,
        num_samples=1000,
        kernel_kwargs=dict(init_strategy=init_to_median(num_samples=1000)),
    )
    ```

=== "VI"

    ```python
    from jaxspec.fit import VIFitter
    from numpyro.optim import optax_to_numpyro
    from optax import cosine_decay_schedule, lion

    fitter = VIFitter(model, prior, obs_conf, sparsify_matrix=True)
    result = fitter.fit(
        num_steps=100_000,
        optimizer=optax_to_numpyro(lion(cosine_decay_schedule(1e-3, 100_000, alpha=1e-2))),
    )
    ```

## Posteriors

The posterior mean and standard deviation of each parameter, pooling the five runs of each method,
as the distance to the truth in units of the posterior standard deviation of NUTS. NUTS and VI ran on
the spectra with 0, 6, 12, 18, 24 and 30 lines, the nested samplers and SIXSA up to 12 lines.

=== "0 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 0 lines](emission_lines_posteriors_00.png)

=== "6 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 6 lines](emission_lines_posteriors_06.png)

=== "12 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 12 lines](emission_lines_posteriors_12.png)

=== "18 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 18 lines](emission_lines_posteriors_18.png)

=== "24 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 24 lines](emission_lines_posteriors_24.png)

=== "30 lines"

    ![Posterior mean and standard deviation of each method for the spectrum with 30 lines](emission_lines_posteriors_30.png)
