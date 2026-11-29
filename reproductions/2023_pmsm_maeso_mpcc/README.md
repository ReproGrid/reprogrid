# MAESO observer and predictive current constraints for a PMSM drive

Two independently checked submodels from Liu et al., IEEE TPEL. The observer calculation covers three parameter sets and five frozen mechanical speeds. The current calculation covers 135 two-step nominal optimizations. The original speed-reversal experiment remains open. [Paper](https://doi.org/10.1109/TPEL.2022.3225626)

Run from the package root with Python 3.12. Use an isolated environment and install the pinned scientific dependencies.

```sh
python -m pip install -r requirements.txt
python src/observer.py > results/observer.json
python src/current.py --all-cases > results/current.json
python src/plot.py
```

The current output lists initial currents, references, optimal voltages, predicted currents and active constraints. Indices 0–5 are voltage faces. Indices 6–21 are current faces over the two prediction steps. The figure uses those indices for each operating point. The upper panel evaluates the analytic discrete spectral radius over positive bandwidths.

[Scope, assumptions and limitations](reports/REPORT.md) · [Numerical output](results/)
