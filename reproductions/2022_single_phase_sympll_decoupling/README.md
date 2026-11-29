# PCC operating voltage in a single-phase weak-grid PLL

Table I gives a 110 V RMS grid source and 20 A peak current at zero power-factor angle. Fig. 7 senses the PCC. At 9 and 11 mH the PCC peaks are 144.922 and 139.367 V, giving first crossovers of 145.651 and 117.477 Hz. Both agree with the 146 and 116 Hz Fig. 14 labels within the frozen ±5 Hz.

The earlier model used the grid-source peak for both PLL operating points, giving 121.640 Hz at 11 mH. This package covers unshaped low-frequency small-signal crossings; measured losses, ADC and PWM timing remain unverified.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Return ratios for two grid inductances and first crossover versus inductance under the PCC-voltage and fixed-source-voltage assumptions.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TIE.2021.3112989)
