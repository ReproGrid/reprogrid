# Checking four LLC operating points against the published oscillograms

Each capture supplies a measured switching period independent of the output voltage used to specify the load. Figures 6–9 have ten horizontal divisions. We used equivalent-polarity crossings of the first voltage channel. The four periods span 9.376–9.398, 11.805–11.850, 8.297–8.309 and 9.116–9.138 µs, respectively. This spread reflects the available crossings in each image. The figures provide no timebase calibration certificate or acquisition metadata. [Source, pp. 4033–4034, Figs. 6–9](https://doi.org/10.1109/TPEL.2018.2875058)

| Mode | Scope frequency (kHz) | Source output (V) | Load power (W) | Model output (V) | Model − source (V) |
|---|---:|---:|---:|---:|---:|
| 1 | 106.53 | 100 | 105 | 99.46 | −0.54 |
| 2 | 84.45 | 230 | 242 | 222.90 | −7.10 |
| 3 | 120.44 | 300 | 786 | 286.78 | −13.22 |
| 4 | 109.57 | 417 | 1100 | 394.04 | −22.96 |

These four voltage comparisons are descriptive. No tolerance was previously frozen for these particular voltage outputs. The scope frequencies replace a single assumed 100 kHz drive. The model uses 390 V input, 2:1 turns, 62 µH and 32 nF series elements and a 382 µH magnetizing inductance. Each load is fixed at its stated operating point as V²/P and reflected into each branch using the fundamental harmonic approximation. Mode 3 uses the stated 2:1 branch load allocation. Source voltages therefore also enter the model through the load estimate. The bridge voltage is square, and the output is inferred from the fundamental of the shunt-branch voltage. Recomputing the tank RMS currents with 301 versus 151 odd harmonics changes every current ratio by less than 0.000001.

**Mode 3 current.** The source text states that tank 1 carries more current than tank 2. It gives no numerical ratio. The earlier audit assigned 2.0 as a rough visual estimate with an absolute tolerance of 0.25. At the earlier 100 kHz drive the model gives 1.281, outside that earlier band. Both traces in Fig. 8 have the same 2 A/div scale. Using their largest connected colored paths, subtracting the mean from each trace and computing AC RMS over two distinct one-cycle windows yields ratios of 1.252 and 1.257. The linear tank predicts 1.218 at the scope-derived 120.44 kHz. Vertical scale cancels in this ratio. The two readings quantify repeatability within this one graph. Probe calibration, offsets and absolute DC current remain unspecified.

**Resonance.** The listed 62 µH and 32 nF give 112.992 kHz compared with the stated nominal 100 kHz. The difference of 12.992 kHz exceeds the earlier ±3 kHz tolerance. Scope switching frequency can depart from series resonance during regulation. These newly recovered operating points leave the resonance discrepancy open. Nonlinear diode conduction, dead time, parasitic capacitance, measured tank values and ZVS transitions are outside the linear equivalent model. The work covers the four static operating points and branch current ratio.

The figure and numerical outputs can be regenerated from the aggregate measurements in this package. [Operating point data](../results/operating_points.json) · [Scope readings](../results/scope_readings.json) · [Model response](../figures/operating_points.png)
