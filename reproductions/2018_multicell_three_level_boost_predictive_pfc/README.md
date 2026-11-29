# Single-module boost PFC current harmonics and controller timing

Fig. 15 reports 1.97% current THD with a registered tolerance of ±0.45 percentage points. The earlier 3.123% result belongs to three modules at 2.4 kV and 15 kW. At the published one-module point of 500 V, 7.85 kW and a 1100 V DC link, immediate updates give 0.349%. A triangular-carrier edge-window model using the 3 µs execution time gives 0.519%.

A full update-period delay gives 1.655%, inside the numerical band. The hardware latch timing needed for that assumption is undocumented. Voltage-loop gains, the relative sampling phase, grid-voltage harmonics and the analyzer window remain open.

## Rerun

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script regenerates the figure, parameter sweep and numerical comparisons.

![Simulated line current at 500 V and 7.85 kW, with harmonic spectra for two update timings.](figures/result.png)

[Report](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPEL.2017.2780244)
