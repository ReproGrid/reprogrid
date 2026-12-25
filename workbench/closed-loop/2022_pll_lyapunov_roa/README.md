# Closed-loop workbench study

With grid voltage at 0.20 pu, the PLL recovers after faults lasting 80, 110 and 130 ms. It slips at 140 ms, matching Table I. The averaged three-phase bridge closes the current loop around measured currents and drives the PLL from terminal voltage. The four Lyapunov values are 0.3017, 0.5495, 0.7291 and 0.8144 versus 0.2974, 0.5496, 0.7318 and 0.8199 in the paper. The largest absolute error is below 0.0056 at both steps, inside the archived ±0.01 tolerance.

At 130 ms the trajectory recovers outside the sufficient guarantee. Raising residual voltage from 0.20 to 0.21 pu also restores synchronism at 140 ms in a sensitivity test. A separate switched bridge tests slip with 200 µs delay. We chose the filter, inner loop, carrier and sampling. The switching details and current beats in Figs. 5–6 and hardware remain unverified.

电网电压跌至 0.20 pu 后，分别在 80、110、130 和 140 ms 切除故障。三相平均桥用并网点电压驱动锁相环，实测电流反馈到桥臂。前 3 组恢复同步，140 ms 发生滑极，与表 I 一致。表中四个能量值为 0.2974、0.5496、0.7318、0.8199，工作台得到 0.3017、0.5495、0.7291、0.8144。两个步长的最大绝对偏差均小于 0.0056，符合归档容差 ±0.01。

130 ms 时虽超出充分条件的保证范围，实际轨迹仍恢复。把残压从 0.20 提高到 0.21 pu，140 ms 也能恢复，后者仅为敏感性试验。另用 200 µs 延迟的开关桥检查滑极。滤波电感、内环、载波与采样由我们设定，图 5、6 的开关细节、间歇性电流振荡与硬件尚未核实。

## Table I and the boundary of the guarantee

The fault starts at 0.5 s. The nominal grid is 1 pu with SCR 2, d-axis current 1 pu, q-axis current zero and PLL gains 20 and 200. The original reduced model treats current tracking as ideal. At 50 Hz, inferred from the reported h, the pre-fault angle is π/6. Equations (9)–(14) give 0.662446 for the critical level versus 0.6624 in the manuscript. The original check requires an error below 0.0001. The ±0.01 band for the four energy readings comes from the earlier reproduction archive. The paper supplies the values and synchronization outcomes.

| Fault duration | Table I | PHIL, 5 / 2.5 µs | Certified | Returns |
|---|---:|---:|---|---|
| 80 ms | 0.2974 | 0.30173 / 0.30173 | yes | yes |
| 110 ms | 0.5496 | 0.54948 / 0.54948 | yes | yes |
| 130 ms | 0.7318 | 0.72910 / 0.72910 | no | yes |
| 140 ms | 0.8199 | 0.81438 / 0.81438 | no | no |

The certificate is sufficient. In the 130 ms case it leaves the outcome open. We use the original real-trajectory column for synchronization. The eight comparisons are counted once across both step sizes. Numerical repeats and decisions derived from the same energy values add no further matches.

## Circuits and measurements

The fast cases use lossless series inductors with 0.1 pu filter and 0.5 pu grid reactance, a split 4 pu link and measured PCC feedforward. A 1 kHz proportional tracking term and rotating reference derivative approximate the ideal current source in Fig. 1. The control holds for 10 µs. Reducing the electrical time step alone changes little for lossless inductors under held voltages. Halving the controller period separately reduces the energy error relative to the independent continuous solution in all four cases. The slow cases use a 250 Hz tracking term.

In the PWM cases an independently selected 250 Hz dq PI controller with a 50 Hz zero and decoupling drives a 5 kHz triangular carrier with one full period of delay. The PLL uses interval-mean voltage. Electrical steps are 1 and 0.5 µs. Only the 140 ms case completes a full slip before the 1.2 s plot ends. No claim is made for exact switching transients or long-term recovery of the PWM cases. The stress cases vary residual voltage at 140 ms. None replaces a Table I case.

The PLL integrates measured q voltage. We read the unwrapped angle and integral at clearing and normalize with the restored voltage. No paper trajectory, stability label or energy enters the controller. For the original averaged tests we track return for two seconds after clearing. The supplied comparisons include both grids, measured operating points and a direct continuous solution with its q-axis algebraic loop eliminated. Inverting the continuous solution separately for each reading is diagnostic only.

## Repeat the checks

Run `python3 analyze_release.py` with NumPy and SciPy for the continuous reference. Add `--replay` with PHIL configured to remeasure every circuit, verify waveform hashes and recompute the comparisons. The source values and trial settings are in [protocol.json](protocol.json), with [measured results](comparisons.json).

[Paper](https://doi.org/10.1109/tpwrs.2021.3089025) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
