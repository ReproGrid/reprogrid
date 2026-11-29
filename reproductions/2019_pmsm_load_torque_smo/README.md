# Steady torque and load-response time of a PMSM observer

At 500 rpm and 3 Nm, the steady estimate of 2.99003 Nm agrees with 2.98 ± 0.04 Nm. Fig. 10(a) marks the actual load-response duration near 0.07 s. An assumed linear 70 ms load ramp produces a 0.0907 s model settling time against the 0.57 s Table III response time, outside the frozen ±0.08 s.

The paper describes time to the indicated average torque and does not specify a 2% settling criterion. Measured actuator traces, speed-dependent effects and bench filtering remain unavailable. An approximately 0.57 s loading ramp inferred from the response target disagrees with the Fig. 10(a) load annotation.

## Rerun

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script regenerates the figure, parameter sweep and numerical comparisons.

![Ideal-step and 70 ms ramp estimates at 500 rpm and 3 Nm, with paired timing comparisons at four experimental operating points.](figures/result.png)

[Report](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPEL.2018.2881217)
