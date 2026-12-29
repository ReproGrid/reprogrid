# Closed-loop workbench study

The speed difference across shaft 2 feeds back to the induction drive in the six-inertia thruster. Inferring stiffness from shaft torque and speed gives undamped modes of 9.41593 and 101.49797 Hz against 9.42 ±0.12 and 101.55 ±0.8 Hz. The upper endpoint of the 50 Hz design in Fig. 13 gives 4.54595 dB against 4.54 ±0.06 dB.

Only two modes and one design margin are verified. The upper plots use an independent motor, field-oriented controller and limits. The lower plots test an alternate crossing in the ideal torque model. The original 50 Hz settings remain stable. Motor windings, drive limits, firmware and HIL waveforms remain unverified.

六惯量推进轴系，第二轴的转速差反馈至感应电机转矩指令。按表 I 的转矩与转速关系反算轴刚度，第一、第三阶无阻尼频率分别为 9.41593 和 101.49797 Hz，原值 9.42 ±0.12 和 101.55 ±0.8 Hz。图 13 的 50 Hz 设计上端增益裕度为 4.54 ±0.06 dB，复算 4.54595 dB。

仅验收两阶频率和一个设计裕度。上图为独立电机、转子磁场定向控制及限幅下的通气响应。下图检验理想转矩模型中改选交越频率的风险。原 50 Hz 参数稳定。原机绕组、限流、固件和硬件在环波形未核实。

Table I and Eqs. (1), (8)–(16). Section III reports 9.42 and 101.55 Hz, Fig. 13 reports 4.54 dB. The archived absolute tolerances are 0.12 Hz, 0.8 Hz and 0.06 dB. Their registration date is unknown. Each target is counted once. Relative speed and total shaft torque sampled at 62.5 and 31.25 microseconds identify the spring constants after subtracting parallel damping. The undamped eigenproblem and high design endpoint use these constants and the published inertias. The independent check starts directly from the tabulated data.

The 2 MW, 1200 V, 1790 A RMS drive uses a squirrel cage motor with independently selected windings, sampled rotor-flux-oriented current control, modulation limits, inverse Park transformation and a two-level bridge. The 24 s averaged drive runs from rest with an assumed ramp. Propeller torque is proportional to squared speed. Ventilation events at 10, 15 and 20 s have a 20 ms release, 20 ms hold and 20 ms return. Derivative feedback runs from 15 to 15.4 s and the lower GI design follows it. The two 4 kHz switching tests and other isolated controls start near 1200 rpm and apply the same load dip at 2.4 s. Carrier-synchronous samples are not a measurement of within-cycle ripple. These are internal checks. The load acts on the last inertia as in Eq. (1) and Fig. 2. The load column in the accepted manuscript's Eq. (2) places the entry on row 5. The motor input used for design is unchanged.

Conditional design test. Keep Table I and K = 18131.7, choose the phase crossing at 258 rad/s and damping coefficient 100 rad/s, and solve Eq. (11) for the GI frequency. The selected crossing meets the local 3 dB requirement and the first-mode phase deficit stays below 10 degrees. Another crossing near 34.984 Hz has negative margin. Exact rational Routh arithmetic gives two right-half-plane poles. Increasing the coefficient to 120 and recomputing the frequency eliminates the unstable pair. Check all crossings and the closed-loop poles before accepting a design. This concerns sufficiency of a single crossing check and does not invalidate the published 50 Hz example or establish hardware failure.

Run python3 analyze_release.py --certificate for the exact check using the Python standard library. Run python3 analyze_release.py with NumPy and SciPy to independently compute the relative-coordinate poles, crossings and sensitivities. With the PHIL environment configured, use python3 analyze_release.py --replay to regenerate comparisons.json. The six-state angular dynamic stiffness determinant and the eleven-state realization are checked against one another.

[Paper](https://doi.org/10.1109/tpel.2023.3334486) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
