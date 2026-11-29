# Three traction-feeder resonances

The specified 0.1 Ω, 1 mH and 200/100/60 µF give 355.881, 503.292 and 649.747 Hz. Each agrees with the 355, 503 and 650 Hz labels in Fig. 15(b) within ±15 Hz. Switched-edge integration also recovers the 420, 530 and 630 Hz modulation lines.

Table III lists 432, 611 and 789 Hz. All three remain outside tolerance. An effective inductance near 0.679 mH would explain their scale, but the physical network or referral convention is unknown.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Feeder admittance for three capacitor banks, compared with the distinct frequency labels in Fig. 15(b) and Table III.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TTE.2022.3141445)
