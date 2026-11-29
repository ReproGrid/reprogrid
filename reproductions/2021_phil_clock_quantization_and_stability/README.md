# Dual-clock delay quantization in a PHIL interface

The minimum, maximum and delay-step span agree exactly at 10, 30 and 80 µs in Table I, Case A. Independent Nyquist counts confirm Fig. 5 stability at 450 and 550 µs and instability at 650 µs.

A 20 µs simulator step gives 140–220 µs versus 140–240 µs in the table. A 50 µs step gives 150–250 µs versus 160–240 µs. The frozen exact-match criterion is retained. Original hardware timestamps are unavailable.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![A phase-resolved delay map for the digital simulator and interface clocks, with fixed-delay phase margins at two unity-gain crossings.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TIE.2020.2972454)
