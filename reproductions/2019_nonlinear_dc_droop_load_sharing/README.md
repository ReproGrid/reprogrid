# Usable load current under nonlinear DC droop

With 400 V open circuit, 20 V droop and the specified 0.2 Ω feeder, elliptic droop gives 1.97014 pu against 1.96 ± 0.025 pu. Linear droop gives 1.80000 pu against 1.76 ± 0.025 pu.

Both bands overlap at 0.2191–0.2884 Ω. This inverse interval does not identify the feeder used in Fig. 11.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Usable load current at the 380 V boundary and the feeder-resistance intervals compatible with Fig. 11 for two 25 A sources.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPEL.2019.2893686)
