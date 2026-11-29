# Alternating convergence in the four-bus Volt–VAR outer loop

The closed-switch matrix on manuscript p. 7 gives +0.73405 and −0.56505. The first agrees with +0.73 ± 0.01. Both magnitudes are below one, supporting local convergence of this linear iteration.

The text lists +0.56 for the second mode. Allowing ±0.0005 on every printed entry keeps this root between −0.56604 and −0.56406. An unrounded matrix and measured error trajectories are unavailable.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Mode sensitivity to cross-coupling between the two inverters, with eight discrete updates from four initial error vectors.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TSG.2018.2840965)
