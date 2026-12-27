# Closed-loop workbench study

Fig. 3 holds PCC voltage at 1 pu with SCR = 2, line R/X = 1 and a 1 pu current cap. Measured voltage and current close two PI loops around an averaged three-phase bridge, a 100 µH choke and the grid. At 25 and 12.5 µs, discharge reaches 0.86118 and 0.86117 pu. Charge reaches −0.50781 and −0.50779 pu. Both pairs meet the archived ±0.01 pu tolerance for 0.86 and −0.51 pu.

Only two static readings in Fig. 3 are accepted. For the separate rated-charge case in Fig. 13(b), SCR = 1 and R/X = 0.1. Directly applying the −0.12 pu gain in Eq. (23) with synchronized steady current at most 1.5 pu gives P above −0.952 pu. Gain conversion, sampling phase and current limiting need confirmation. Dynamic and hardware-in-the-loop results remain unverified.

图 3 的静态试验固定并网点电压为 1 pu，短路比为 2，线路 R/X 为 1，电流上限为 1 pu。三相平均桥接入 100 µH 电感和电网，电压与电流双环根据实测信号调制。按 25 和 12.5 µs 步长，放电功率为 0.86118 和 0.86117 pu，充电功率为 −0.50781 和 −0.50779 pu。两组都在原图 0.86 和 −0.51 pu 的归档容差 ±0.01 pu 内。

只验收图 3 两个静态读数。另查图 13(b) 的额定充电。在短路比 1、R/X = 0.1 下，若按式 (23) 直接代入标幺增益 −0.12，且同步稳态电流不超过 1.5 pu，可推出有功大于 −0.952 pu。增益换算、采样相位和限流实现仍需确认。动态试验与硬件在环均未验收。

## Reproduced target

The accepted manuscript places Fig. 3 on PDF page 6. Two historical comparison rows point to page 9. The labels and the figure number identify the intended comparison. The archived absolute tolerance is 0.01 pu. Its original registration date is unconfirmed.

| Power at the PCC (pu) | Figure | 25 µs | 12.5 µs | Independent phasors |
|---|---:|---:|---:|---:|
| Discharge | 0.86 | 0.86118 | 0.86117 | 0.86143 |
| Charge | −0.51 | −0.50781 | −0.50779 | −0.50788 |

The three-phase base is 200 kVA with 563 V phase peak at 50 Hz. The peak current base is 2S/(3V), consistent with the rounded 236 A in Table I. A 1300 V dc source supplies three averaged legs, each connected through a 100 µH choke to an RL grid. Both PI loops use the SI gains in Table I. Centered duty commands, voltage-command feedforward, choke decoupling, current-reference clipping and integrator tracking are implementation choices. The current controller uses the clipped reference in amperes.

The two static tests hold voltage at 1 pu and disable virtual impedance. Following the constant-voltage setup, we use an independent angle servo with a 0.25 s magnitude ramp to reach a 1 pu current boundary from either side. The inner protective cap remains 1.5 pu and stays inactive during these tests. No reference power or paper value drives this servo. The active power comes from fundamental voltage and current measured in the last five cycles. Logging every fifth electrical step samples all four or eight phases of the 100 µs control cycle. Sampling only the update instant biases the measured power. The angle limit follows from the current constraint and |Z| = 1/SCR. The power-angle derivative is positive throughout the feasible interval for these static cases, so both endpoints are extrema.

## Separate dynamic check

Eleven other cases implement the power swing, reactive integrator, virtual impedance option and latched voltage compensation in Figs. 5 and 11. These include terminal voltage at or below 0.97 pu as the enabling condition, a 1 s command step, a 1.5 pu circular current-reference limit, and an independent anti-windup rule for the voltage PI. The controller starts at nominal voltage with the latch inhibited during the first 50 ms for initialization. The nominal sample period is 100 µs. One sensitivity case uses 50 µs. The dynamic cases are independent implementations. The remaining eight static variants test voltage and R/X sensitivity.

For Fig. 13(b), assume the signed injected reactive power convention, Vg = 1, Qref = 0, SCR = 1, R/X = 0.1, kV = 12.5 and kg = −0.12 in per unit. At a synchronized, compensated equilibrium, Eq. (23) gives V = 1 + 0.04 Q. If |I| ≤ 1.5, then |Q| ≤ 1.5 V, so V ≤ 50/47. The grid phasors require P ≥ V²/√101 − V. Substituting 0.099 as a strict lower bound for 1/√101 gives P > −4205/4418 > −0.952 pu. The same conservative bound holds with the SI voltage coefficient converted to 12.490155 pu. A terminal current constraint is an assumption here. A reference limiter alone cannot guarantee that bound during a transient.

An independent positive control changes kg to −0.20. For the displayed kV it admits P = −1 at V ≈ 1.137567 and |I| ≈ 1.337286 pu. This establishes existence only. The measurement timing, feedforward, limiter implementation and gain normalization on the original test bench are unknown. The native current reference first clips around 2.15 and 2.13 s for the two nominal grids. Sample times and reported power depend on timing and step size. These tests do not establish a failure of the physical converter or the strategy in general.

Use Python with NumPy and SciPy. Run `python3 analyze_release.py` for the independent calculations, then `python3 analyze_release.py --replay` with PHIL configured as below to regenerate [all measurements](comparisons.json). [Protocol, sources and assumptions](protocol.json) contain no source figures or third-party implementation.

[Paper](https://doi.org/10.1109/tpel.2026.3665555) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
