# Spectra

The benchmark uses three synthetic spectra, simulated for the *NewAthena* X-IFU:

| Spectrum | Model | Free parameters | Exposure | Counts (0.5–10 keV) |
|---|---|---|---|---|
| [Perseus-like cluster](perseus.md) | `tbabs*bvapec` | 11 | 100 ks | 34k |
| [Tycho-like supernova remnant](tycho.md) | `tbabs*(bvnei+bvnei+powerlaw)` | 16 | 50 ks | 40k |
| [Emission lines](emission-lines.md) | `tbabs*(powerlaw+bbodyrad+N×gauss)` | $5 + 3N$, $N = 0$ to $30$ | 25 ks | 66k to 90k |

## Setup

- Simulated with `fakeit` in XSPEC 12.15.1, without background, through the X-IFU responses
  `new_athena_xifu_mar_v2_4eV_gaussian.rmf` and `new_athena_xifu_mar_v2_no_filter.arf`.
- Optimally binned ([Kaastra & Bleeker 2016](https://doi.org/10.1051/0004-6361/201527395)) with
  `ftgrouppha grouptype=opt`.
- Fitted with the C-statistic in the 0.5–10 keV band.
- Abundances from [Wilms et al. (2000)](https://doi.org/10.1086/317016), cross-sections from
  [Verner et al. (1996)](https://doi.org/10.1086/177435), AtomDB 3.1.3 for the plasma models.
- The spectra and both responses are in the [`data`](https://github.com/renecotyfanboy/XraySpectroBenchmark/tree/main/data) folder of the GitHub repository, stored
  with Git LFS.

## Priors

Each page lists the true value and the prior of every free parameter. $\mathcal{U}(a, b)$ is a uniform prior and
$\log\mathcal{U}(a, b)$ a uniform prior on the logarithm. Parameters that are not listed are frozen at their
XSPEC default value unless stated otherwise.

## Posterior predictive checks

Each page shows 100 spectra simulated from posterior samples obtained with `nessai`: the line is
their median and the bands their central 68 and 95 %. The grey points are the simulated data with
Poisson error bars, regrouped to at least 50 counts per bin for display, and the lower panel shows
the residuals $(D - M)/\sqrt{M}$.
