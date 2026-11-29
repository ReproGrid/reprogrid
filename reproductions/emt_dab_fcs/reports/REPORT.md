# Control-step identification and out-of-window voltage prediction

The two source curves in Fig. 8(a,b) are published simulations. They use a 300 V input, a 300 V regulation target, and a resistive load step from 900 Ω to 90 Ω at 50 ms. The adaptive duty step is disabled and the voltage-change cost has zero weight. Table I gives 20 kHz and 300 µH. Output capacitance and the simulated control-clock rate are individually unspecified.

## Early current identifies an effective control grid

We read the low-phase-shift branch of Eq. (1) in reverse using only the μ = 3 current ramp from 51.1 through 65.0 ms. These 37 image columns cover 0.53 to 2.81 A. While the controller takes one positive duty increment each period, a duty slope of 4.00218 per second and Eq. (6) imply an effective clock of 99.95 MHz. Two shorter windows within this ramp imply 98.43 and 101.91 MHz. This identifies the combination of candidate spacing and step count under the three-candidate interpretation illustrated in Fig. 5. The physical processor clock is undocumented.

Under the same load and time window the integral of converter current minus load current, regressed against the figure voltage, gives an effective capacitance of 373.76 µF. The two subwindows give 370.36 and 387.56 µF. This tests the existing working value of 380 µF, which remains fixed. The figure and the calculation concern the averaged model.

## Voltage recovery after the identification window

Each control period evaluates centered candidate phase shifts with the two-period voltage predictor of Eq. (4). The chosen duty applies one period later. Between control updates capacitor voltage follows the closed-form constant-current resistive-load response. For both candidate counts, the prediction uses the unrounded clock from the μ = 3 current ramp. Neither voltage settling time enters parameter identification.

| Candidates | Fig. 8 arrow | Frozen 150 MHz model at ±1% | Fig. 8 centreline at ±1% | Identified-clock model at ±1% | Same-band difference | Original time tolerance |
|---|---|---|---|---|---|---|
| 3 | 200 ms | 170.70 ms | 146.90 ms | 146.30 ms | −0.60 ms | 20 ms |
| 21 | 35 ms | 27.00 ms | 17.32 ms | 15.25 ms | −2.07 ms | 8 ms |

The original arrow comparisons retain one failure and one boundary pass at 150 MHz. The predictions at the independently inferred clock miss both arrow durations. Using the same ±3 V band on model and source simulation gives differences within the existing time tolerances for both panels. The text provides no numerical threshold for its arrows. Results include last-exit times for ±0.5%, ±1% and ±2%. Varying the original curve’s vertical readout by two image pixels gives a slow-panel ±1% interval of 138.71–148.01 ms. The fast-panel readout stays at 17.32 ms under this perturbation; its time resolution is about 0.37 ms per column. Neither number is a hardware measurement.

[Source article](https://doi.org/10.1109/TIA.2021.3135373)
