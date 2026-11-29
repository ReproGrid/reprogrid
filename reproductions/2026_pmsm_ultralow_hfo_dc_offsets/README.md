# Low-speed stability of a surface-PMSM flux observer

For 14 pole pairs and an observer natural frequency of 30 rad/s, the conventional PI branch crosses marginal stability at 20.46278 rpm, inside the frozen ±1 rpm band around the paper’s approximate 20 rpm.

Substitution of Eq. (48) in Eq. (47) gives the square of electrical speed for the adaptive constant term. Eq. (49) lists twice that value. Both are positive at nonzero speed. Bench ADC offsets, dead time and zero-speed operation were not replayed.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![The conventional observer's dominant pole against speed and natural frequency, with the zero-growth boundary and an adaptive-PI comparison.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TTE.2026.3664801)
