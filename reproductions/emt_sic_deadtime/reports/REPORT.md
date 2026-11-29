# Why the voltage and cursor intervals differ

In the 600 V, 2 A, 50 kHz experiment the scope cursors in Fig. 20 span 124.6 ns. The monitor reports 125.0 ns. Tracking the median cyan drain-voltage ordinate from its initial to its final plateau gives the 10% crossing 28.43 ns after the first cursor and the 90% crossing 109.23 ns after it. The middle 80% of the voltage transition thus occupies 80.81 ns. The remaining two segments are 28.43 and 15.37 ns. These quantities can be read without inferring the device capacitance or fitting the model to the waveform. [Paper, Fig. 20, printed page 7](https://doi.org/10.1109/TPEL.2016.2645578)

| Timing comparison | Source (ns) | Model (ns) | Model − source (ns) | Criterion |
|---|---:|---:|---:|---|
| Full interval, online monitor | 125.0 | 90.0 | −35.0 | Outside previously frozen ±20 ns |
| 10–90% drain-voltage interval, digitized | 80.81 | 72.00 | −8.81 | Descriptive new comparison |

The independent charge model holds the current at 2 A and uses a constant 150 pF per device, with the two device capacitances adding at the switching node. Its full voltage transition takes 90 ns and the 10–90% interval takes 72 ns. Inferring a constant capacitance from the 10–90% slope gives 168.35 pF per device. Treating all 124.6 ns as capacitor charging gives 207.67 pF. Neither is an independently measured device parameter. The early and late segments include real voltage slew and may contain sensing, gate-transition or nonlinear-capacitance effects. This single waveform cannot separate their individual contributions.

Table IV lists programmed post-turn-off dead times at seven load currents. At 7 A and 12.5 A the programmed delay is 60 ns in both cases, while the constant-capacitance charge times are 25.71 and 14.40 ns. The current sweep therefore compares circuit charge time to published controller settings. A programmed delay at another current supplies no independent drain-voltage rise-time measurement.

The pixel reader uses the published cursor separation for the horizontal scale. Fractions are set between plateau medians, and crossings are linearly interpolated between adjacent columns. The 5–95% interval is 88.77 ns. Probe bandwidth, threshold detection, gate behavior and voltage-dependent capacitance are needed for a full timing model. Full converter losses and hardware operation were not reproduced. [Timing data](../results/timing_windows.json) · [Timing and parameter plot](../figures/timing_windows.png)
