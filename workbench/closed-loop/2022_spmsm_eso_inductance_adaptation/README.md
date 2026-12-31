# Closed-loop workbench study

Can the drive estimate winding inductance at 400, 1000 and 1500 rpm? Three-phase current feedback drives an extended state observer and predictive current controller. We corrected our prediction order and aligned the modulation angle with the electrical sampling grid. Fig. 6 gives about 175 H⁻¹, with an archived tolerance of ±2 H⁻¹. Steady window means across both grids and all three speeds span 175.35–175.42 H⁻¹. They count as one comparison. Startup peaks depend on our assumed initial state and enable time.

At a 100 Hz setting, Eq. (21) gives a 12.219 Hz half-power bandwidth in the frozen-inductance disturbance channel, outside 100 ± 2 Hz. This comparison concerns that channel alone. We use an averaged bridge with an assumed 300 V DC link and additional tests at 200 and 400 V. Current levels are estimated from Fig. 6. The speed PI is independent. Actual modulation, limits, startup logic, drive bandwidth and bench traces remain open.

表贴式永磁同步电机在 400、1000、1500 rpm 下，能否估出绕组电感？我们用三相逆变器的电流反馈驱动扩张状态观测器和预测电流控制器，更正了旧程序中预测量的更新顺序，并按电气步长对齐调制角。图 6 的逆电感参考值约 175 H⁻¹，归档容差 ±2 H⁻¹。两个步长、三个转速下的稳态窗口均值为 175.35–175.42 H⁻¹，计作一项。图中启动尖峰来自独立设置的初值和自适应投入时刻。

式 (21) 代入 100 Hz 后，固定电感估计的扰动通道半功率带宽为 12.219 Hz，未达到 100 ± 2 Hz。这个差异仅涉及该通道。工程采用平均桥，主算例假设母线 300 V，另测 200、400 V。电流台阶按图 6 估读，速度 PI 为独立设计。原调制、限幅、启动策略、整机带宽与台架波形未核实。

## Tested scope

Run `python3 analyze_release.py --replay` using Python 3, NumPy, SciPy and a compatible PHIL installation. This reopens ten pairs of electrical grids, checks their trace digests and recalculates the comparisons from the saved circuit definitions. See protocol.json for trace windows, assumed values and the manuscript digest. The two scalar tolerances come from the archive. Their original registration time is unknown.

* **Fig. 6** A 5.7 mH surface PMSM, four pole pairs, 100 µs control period, 2.5 µs dead time and the proposed observer and predictive control. Use the rpm400, rpm1000 and rpm1500 projects ending in large for the three fixed speeds. The initial L is twice nominal as a stress test. A 15° electrical offset avoids ambiguous phase signs at exact current zeros. Three 100 ms windows per speed and grid give the single steady inverse-inductance comparison. The largest difference between the two grids in these windows is 0.00303 H⁻¹. Direct winding reconstruction from the actuated duties and measured currents is an internal check only.
* **Numerical timing** In backward Euler the n right endpoints are at h through nh, where h is the electrical step. Their mean is (n+1)h/2. The serialized grids rotate the held voltage and dead-time compensation at that center, using the same 100 µs control clock. The midpoint negative control instead uses 50 µs on both grids. Its 1500 rpm first-window means are 166.508 and 170.810 H⁻¹. This discrepancy depends on the simulator timing.
* **Observer channel** Freezing the reciprocal estimate in Eq. (19) gives the disturbance channel of Eq. (14). At 100 Hz the Eq. (21) values yield 12.219 Hz continuously and 12.274 Hz with Eq. (26) forward Euler. Substituting −(2πf)² for the second gain gives 100 Hz continuously. This is a separate positive control. All motor projects retain the printed coefficients.
* **Further probes** The 900 rpm cases exercise the 2 to 6 A commands from Figs. 7 and 8. The independent servo connects shaft torque, inertia and a speed controller. No additional paper agreements are inferred from these cases. The zero-angle test, DC-voltage sweep, software guards, clipping and independent load sequence are sensitivity probes. The setup is a numerical experiment without hard current protection, switching harmonics or measured hardware validation.

[Paper](https://doi.org/10.1109/tie.2021.3095816) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
