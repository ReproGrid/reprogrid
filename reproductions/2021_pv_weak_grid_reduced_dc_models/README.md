# Reactive-power measurement and the PV transfer limit

At the Table I injection of 0.935 pu and a nominal 0.25 pu shunt, an independent steady-state calculation gives 0.744685 pu when zero reactive power uses the converter-side current. Table II reports 0.74 ± 0.007 pu under the frozen comparison protocol.

Using line-side current gives 0.590902 pu outside the same band. The source signal definition is needed to identify the actual measurement channel. This result covers steady-state power flow.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![High- and low-voltage branches for two zero-Q definitions, with transfer-limit sensitivity to shunt susceptance and injected power.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TSTE.2021.3061296)
