# Measured electrical dwell and voltage levels explain the Fig. 22(b) peak

The experiment states 150 V input, 300 V output and 115 Ω load in Fig. 22. The two scope captures use the same 250 V/div primary channel. In Fig. 22(a) the primary plateau medians are about −152.5 and +150.6 V. In Fig. 22(b) they read about −120.0 and +120.9 V. This is the plotted bridge-node voltage. The DC supply setting and exact gate commands are separate quantities. [Original article, Figs. 22, 24 and 25](https://doi.org/10.1109/TPEL.2023.3235938)

Measured dwell intervals were determined from each pair of bridge voltage channels, before looking at the peak-current comparison. The primary-referred series voltage is the primary bridge voltage minus one half the secondary bridge voltage. Its cycle mean was removed to enforce volt-second balance, then its integral was divided by the published 100 µH inductance. A zero-mean periodic current sets the integration constant. This test uses a 100 µs switching period. No current peak was used to calibrate the observation or the circuit.

| Panel | Source load condition | Measured peak (A) | Measured dwell, nominal levels (A) | Measured dwell and levels (A) | Frozen tolerance (A) |
|---|---|---:|---:|---:|---:|
| 22(a) | 150/300 V, 115 Ω | 9.4 | 8.83 | 9.28 | 0.7 |
| 22(b) | 150/300 V, 115 Ω | 27.0 | 32.34 | 26.77 | 0.7 |
| 24(a), SPS | 70/300 V, 580 W | 28.4 | 26.77 | 25.83 | 1.2 |
| 24(d), MCS | 70/300 V, 580 W | 16.4 | 15.41 | 14.15 | 1.2 |
| 25(a), SPS | 200/300 V, 1153 W | 18.8 | 19.79 | 18.34 | 1.2 |
| 25(d), MCS | 200/300 V, 1153 W | 17.6 | 17.34 | 17.86 | 1.2 |

The earlier command-based Fig. 22(b) model predicted 31.875 A. Using the measured electrical dwell intervals while retaining the nominal terminal levels gives 32.34 A. Using the measured plateau heights at the same dwell gives 26.77 A, within the original 27.0 ± 0.7 A comparison. Shifting the relative channel timing by half a horizontal source pixel moves this result between 26.63 and 26.92 A. This tests timing resolution only. A 250 V/div channel corresponds to about 10 V per vertical raster pixel. Plateau medians use many columns, while systematic vertical gain error remains unknown.

Four peaks pass with measured dwell and plateau values. Both 580 W peaks remain low. The earlier model at that load used controls inferred from the ideal power transfer law. The present timing is obtained from the electrical outputs in the figure and does not reconstruct the original gate pulses. The plotted plateau amplitudes offer no independent evidence of actual DC-bus sag, device voltage drop, probe calibration or current offset. Inductance under load and raw synchronized voltage and current traces would distinguish these effects. [Peak checks](../results/peak_comparisons.json) · [Electrical intervals and levels](../results/bridge_dwell.json) · [Independent integrated-current plots](../figures/voltage_reconstruction.png)
