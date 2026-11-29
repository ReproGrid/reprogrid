# Phase alignment and switching ripple in a three-cell battery

The initial phase traces start near 0°, 20° and 111°. At 20 kHz with three series 100 µH inductors, the calculated ripple is 105.06 mA RMS and 43.90 mV peak-to-peak, falling to 25.94 mA and 5.77 mV at the reported final phases. All four Fig. 7 values (103/43 and 26/6) meet the original ±4 mA and ±2 mV tolerances.

The source describes simultaneous cell startup, while its plotted PWM phases are offset. Coincident rising edges give only 84.76 mA and 33.23 mV. This release covers the two ripple conditions. Intermediate online phase convergence and hardware battery balancing remain open.

## Rerun

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script regenerates the figure, parameter sweep and numerical comparisons.

![Reconstructed inductor-current and capacitor-voltage ripple over two PWM periods at the initial and final phase settings of Fig. 7.](figures/result.png)

[Report](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPEL.2017.2664922)
