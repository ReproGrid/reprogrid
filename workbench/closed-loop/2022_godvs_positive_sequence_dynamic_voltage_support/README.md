# Closed-loop workbench study

The 250 kW PV inverter selects S1, S2 and S3 in the three sags. Positive-sequence voltages extracted from the three terminal phases are 0.55010, 0.51572 and 0.15582 pu at 12.5 µs and 0.55015, 0.51575 and 0.15584 pu at 6.25 µs. All meet the archived ±0.002 pu tolerance against 0.55, 0.5157 and 0.1557 pu in Section V.

Only steady positive-sequence voltage was checked. The original simulations report 0.5145 and 0.1532 pu in B and C. We used an averaged bridge, a simplified PV source and independent current and angle loops. Removing angle smoothing causes oscillation in our C test. Pre-fault transitions, instantaneous current protection, switching waveforms and hardware remain unverified.

250 kW 光伏逆变器在三种跌落下分别进入 S1、S2、S3。工作台从三相端电压提取正序分量。12.5 µs 步长读数为 0.55010、0.51572、0.15582 pu，6.25 µs 为 0.55015、0.51575、0.15584 pu。第 V 节理论值分别为 0.55、0.5157、0.1557 pu，均在归档容差 ±0.002 pu 内。

只核对稳态正序电压。原仿真在 B、C 为 0.5145、0.1532 pu。独立平均桥采用简化光伏源、自设内环与相角滤波。C 工况去掉滤波后出现振荡，说明我们的实现对滤波敏感。未验证故障前过渡、瞬时限流、原开关波形或硬件。

## Three operating points

Use the 250 kW, 250 V line-to-line base on the low side of the 25 kV connection, 480 V nominal DC, 60 Hz, post-fault SCR 10 and R/X 2. Case A has 241.4 kW available and B has 95.4 kW. Both use 0.4 pu positive and 0.3 pu negative sequence at 50 degrees. C has 23.1 kW and a balanced 0.08 pu sag. Positive-sequence current capability is 1.5 pu. The two sequence angles use positive-frequency phasors.

Local time starts at the support trigger. We use post-fault conditions directly, with latched available power and zero current commands for three cycles. The grid estimate comes from terminal sensors, with a 120 Hz notch. Implement the stage decision in Fig. 5 and the three current laws in Fig. 6. S1 maximizes support at the current limit. S2 controls DC voltage and uses the remaining current for reactive support. S3 uses filtered active power in its quadrature command. A separate synchronous current regulator and voltage feedforward drive three averaged legs through a lossless 0.12 pu filter. We chose a 25 µs control period, a 20 ms command ramp and a 5 ms angle filter. The independently modeled array uses a local Norton tangent at maximum power, a 540 V clipping knee and a 30 mF DC link. This does not model the original module curves or the pre-fault SCR 20 transition.

## Readout

| Case | Theory in Section V | 12.5 µs | 6.25 µs | Independent geometry |
|---|---:|---:|---:|---:|
| A | 0.55 | 0.550101 | 0.550150 | 0.550000 |
| B | 0.5157 | 0.515721 | 0.515750 | 0.515700 |
| C | 0.1557 | 0.155816 | 0.155839 | 0.155765 |

Compute the fundamental from the last six cycles of measured terminal phases at 100 µs recording intervals. Tests use the reproduction archive's absolute tolerance of 0.002 pu. Its registration date is unknown. The original simulated B and C values are 0.5145 and 0.1532 pu. Those separate waveforms are outside this check. Current references are bounded but the measured current-vector magnitude briefly exceeds 1.5 pu during engagement. There is no instantaneous protection claim.

The independent calculation searches over terminal voltage, minimizing required active power over feasible angles at each voltage. Run python3 analyze_release.py for this calculation. With the workbench configured below, add --replay to regenerate the comparisons from the solved circuits. Use --dense for a separate recording-cadence check. Each row lists sample count, voltage, current and power in pu over approximately six cycles. Denser records reduce sampling bias. Changing the electrical step alone does not remove the controller hold or recording phase. Only A, B and C count, once each. The other runs test the control clock, DC capacitance, estimated impedance ratio, negative sequence, current limit and angle filter. Direct angle feedback in lag_0 oscillates. It is an implementation stress test, not evidence against the optimization result.

[Paper](https://doi.org/10.1109/tpwrs.2021.3133715) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
