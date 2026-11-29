# LCL resonance, current tracking and sampled-loop stability

The simulation covers a three-phase inverter with a 350 V DC bus, a 110 V RMS grid, a 12 kHz sampling and switching frequency, and one sample of command delay. Under the nominal Table I conditions each inductor is 1.2 mH with 0.2 Ω series resistance, and the shunt capacitor is 6 µF. The independent model uses direct state feedback, an assumed PR cutoff of 10 rad/s, and 160 PWM integration intervals per sample. The main switched run applies its current step at a simulated grid zero crossing at 100 ms. [Original paper](https://doi.org/10.1109/TPEL.2020.2990496)

| Source and conditions | Published | Independent calculation | Frozen absolute tolerance |
|---|---:|---:|---:|
| Fig. 15 resonance with L₁ = 1.6 mH, L₂ = 1.2 mH, additional grid inductance 1.9 mH and C = 6 µF | about 2000 Hz | 2000.1041 Hz | 45 Hz |
| Fig. 13 approximate critical proportional gain with nominal LCL parameters | about 13 | 13.6085 | 1.2 |
| Section VI-A and Fig. 18 with gain 10, A-phase fundamental amplitude before and after the step | 12.86 A and 6.43 A | 12.86153 A and 6.43043 A | 0.65 A each |

The first two rows compare paper scalars. The last row tests tracking of amplitudes also supplied to the model as commands. A sinusoidal fit with a DC offset uses the 60–100 ms and 160–200 ms windows, excluding the right endpoint. The study does not establish the experimental overshoot, settling time, event phase or pointwise waveform error.

The paper simplifies the PR controller to its proportional term for the Fig. 13 design analysis. Its Fig. 19 hardware trace shows oscillations at gain 13. Our sampled PR model at gain 13 and assumed cutoff 10 rad/s has a maximum pole magnitude of 0.99030. Its linear stability boundary reaches gain 13 when the cutoff is adjusted to 17.5011 rad/s. This inverse calculation quantifies sensitivity. The actual cutoff, observer poles and synchronized bench samples are missing. Hardware oscillations can also be forced, so their presence alone does not locate a unit-circle crossing.

The current plot shows the switching simulation; the black stability contour is the unit pole-radius boundary of the sampled model. The open marker denotes gain 10 and cutoff 10 rad/s. The amber diamond marks the inverse calculation. The data also contain an averaged-model comparison, an independently chosen observer and parameter sweeps.

[English figure](../figures/lcl_step_en.png) · [中文结果图](../figures/lcl_step_zh.png) · [Comparison and diagnostics](../results/metrics.json) · [Simulated arrays](../results/traces.npz) · [Inputs and tolerances](../configs/protocol.json)

## Stored arrays

The `samples` array contains time in seconds, converter current in A, capacitor voltage in V and grid current in A. The `switched`, `averaged` and `observer` arrays contain the same four columns followed by the three state references in the same units and the held A-phase voltage command in V. The `gain` array contains proportional gain and maximum sampled-loop pole magnitude. All current and voltage signals are instantaneous A-phase values. The 110 V grid input is RMS.

## Independent passive-network benchmark

The Fig. 15 inductances and capacitor form a second test circuit. We assume Table I winding resistances of 0.2 Ω each and zero extra grid resistance, set the initial stored energy to zero and apply a 1 V source step for 10 ms. The damped mode is 2000.0816 Hz. In each solver we compare capacitor voltage at its own sample times with the exact linear state transition.

| Solver | 2 µs maximum error | 1 µs maximum error |
|---|---:|---:|
| Fixed-step trapezoidal companion circuit | 2.5730 mV | 0.6433 mV |
| ngspice 47 with trapezoidal integration and a step ceiling | 2.5721 mV | 0.6432 mV |

Halving the fixed step reduces its error by a factor of 3.9998. This benchmark addresses passive-network integration. It uses an independent source step and contributes no additional comparison with the paper. Run `python verification/passive_lcl/run.py --ngspice ngspice --out passive-replay.json` with ngspice installed. [Source and frozen tolerances](../verification/passive_lcl/protocol.json) · [Solver measurements](../verification/passive_lcl/comparison.json) · [ngspice documentation](https://ngspice.sourceforge.io/docs.html)
