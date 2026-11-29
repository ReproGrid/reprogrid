# Per-unit base and the two high-frequency LCL modes

Table I gives the same shunt as 1.6 mF and 0.048 pu. At the protocol’s 50 Hz these imply a 0.095493 Ω base. Cases 1 and 2 retain 60 µH. The case-3 setting of 0.5 pu gives 151.982 µH and imaginary parts of 5176.080 and 4548.864 rad/s. Using this base and line X/R = 6, all 12 Table II components meet their original tolerances.

The authors’ unrounded base is unknown. The two alternative bases derived from the grid and converter inductors give 10/12 and 8/12 comparisons within tolerance. The protocol uses 50 Hz, consistent with the sideband separation, and assumes 0.5 pu active power. The result covers the open-loop high-frequency poles.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Resonant branches versus physical grid inductance, and the case-3 frequency residual for each of three Table I parameter pairs.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TIE.2026.3692859)
