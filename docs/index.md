# X-ray Spectroscopy Benchmark

This is the companion site of the paper *Benchmarking advanced X-ray spectral fitting methods in
the NewAthena era*. It gathers the test spectra, models, priors and code used to compare the
inference methods available in X-ray spectroscopy, and aims to grow into a shared benchmark to which
new spectra and new methods can be added.

## What is compared

The paper compares maximum-likelihood minimisation with Levenberg-Marquardt (XSPEC and SciPy),
nested sampling (nautilus, nessai, UltraNest), gradient-based sampling and variational inference
(NUTS and VI), and simulation-based inference (SIXSA). They are tested on three mock
*NewAthena* X-IFU spectra:

- a [Perseus-like galaxy cluster](spectra/perseus.md), 11 free parameters;
- a [Tycho-like supernova remnant](spectra/tycho.md), 16 free parameters;
- an [emission-line spectrum](spectra/emission-lines.md) with 0 to 30 lines, 5 to 95 free
  parameters, to test how the methods scale with dimension.

The XSPEC-based methods run through [bsixsa](https://bsixsa.rtfd.io/), and NUTS and VI through
[jaxspec](https://jaxspec.readthedocs.io/). New test spectra and methods are welcome on the
[GitHub repository](https://github.com/renecotyfanboy/XraySpectroBenchmark).
