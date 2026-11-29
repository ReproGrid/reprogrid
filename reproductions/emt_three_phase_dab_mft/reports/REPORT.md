# Full-load comparison at a waveform-derived bridge lag

The red solid and red dotted voltages in Fig. 14(a) are the measured primary and secondary phase waveforms. Five same-level transitions give lags from 1.915 to 1.987 µs at 25 ns graph binning, with median 1.947 µs. Coarsening the graph bins to 50 and 100 ns gives medians of 1.971 and 2.001 µs. These are readings from the published graph. They constrain the operating point independently of fitting the 100 kW nameplate. [Original article, Fig. 14, Section IV-D and conclusion](https://doi.org/10.1109/TPWRD.2020.2995879)

Figure 14(b) labels the red current as the measurement. Its positive peak is 89.91 A and its negative peak is −87.16 A in the finer extraction. The other plotted model curves approach 96 A. The earlier 97 A peak estimate overstated the red trace. Integrating the plotted primary phase voltage times the plotted current and multiplying by three under a balanced-phase assumption gives 96.69 kW. This is a waveform-derived primary-power estimate. The paper identifies the apparatus as a 100 kW prototype. These quantities have separate roles in the comparisons below.

| Model condition | Primary kW | Secondary kW | Peak phase current (A) |
|---|---:|---:|---:|
| Previous 2.000 µs assumption, listed winding leakage | 114.90 | 114.09 | 101.98 |
| Graph-derived 1.947 µs, listed winding leakage | 112.05 | 111.26 | 99.28 |
| Same lag, 1.247 µH extra on each side | 96.69 | 96.03 | 85.87 |

The previous independent comparisons used 100 ± 8 kW for secondary power and 97 ± 10 A for peak phase current. At 2 µs only the latter comparison passes. Substituting the graph-derived lag still gives secondary power above the original upper bound. The new observations have no separately frozen acceptance threshold.

The paper describes approximately three metres of connecting wire and attributes a small current difference to omitted lead inductance. Imposing the digitized primary-power estimate yields **1.247 µH extra per phase on each side** in this symmetric example. This setting predicts a peak current 4.04 A below the independently read peak. Fitting only peak current gives 0.827 µH per phase per side instead. The two conditional estimates depend on the fitted observable, on splitting the wiring symmetrically, on phase balance and on the illustrative linearized magnetizing slope. The original leads were not measured here. The magnetic FEM flux map, nonlinear cross-saturation and full inrush validation remain open.

The solver propagates each constant-switching-state interval by a matrix exponential and solves the periodic boundary condition. Graph extraction uses the measurement paths, groups their outlines in time bins and computes voltage edge crossings and phase-integral power. Line thickness, differing current magnitudes by winding and the plotted precision limit these estimates. The map uses the range of the five measured delays. [Measured aggregates](../results/graph_readings.json) · [Independent model results](../results/lag_and_leakage.json) · [Sensitivity and phase current](../figures/lag_and_leakage.png)
