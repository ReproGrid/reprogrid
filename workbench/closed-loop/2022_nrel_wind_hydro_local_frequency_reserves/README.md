# Closed-loop workbench study

In the 8 m/s linear model with coefficients evaluated at a speed ratio of 0.8, measured three-phase output first rises and then falls. The Fig. 6 feedback loop gives a right-half-plane zero at +0.047946 and a stable pole at −0.047934 rad/s for k = 0.72. At k = 1.08 the pole moves to −0.095866 rad/s. The zero and two pole magnitudes meet the archived ±0.001 rad/s tolerance around 0.048, 0.048 and 0.096 in Table III on both grids.

Table III gives absolute gains of 0.72 and 1.08. Reading the earlier label as a multiplier gives 0.72 × 1.08 and a pole magnitude of 0.05560 rad/s. The fitted rotor and local wind–hydro coordination runs are separate checks. Original switching controls, field wind, the Nordic system and hardware remain unverified.

在 8 m/s、转速系数取 0.8 的线性模型中，实测三相并网功率先升后降。图 6 反馈增益 k = 0.72 时测得右半平面零点 +0.047946、稳定极点 −0.047934 rad/s。k = 1.08 时极点为 −0.095866 rad/s。表 III 的零点及两个极点绝对值为 0.048、0.048、0.096 rad/s，两步长均满足归档容差 ±0.001 rad/s。

表 III 给出绝对增益 0.72 与 1.08。早期标签把后者写成倍数，若按 0.72 × 1.08 实施，极点绝对值会降到 0.05560 rad/s。气动拟合与同母线水风配合仅作独立试验。原始开关控制、现场风速、北欧大电网与硬件未验收。

## Reading the three comparisons

Table III on page 6 gives absolute feedback gains k = 0.72 and k = 1.08. The old row labels in protocol.json are preserved for traceability. They do not define gain multipliers. The 8 m/s wind input, air density of 1.225 kg/m³, radius 63 m, 7.5 tip speed ratio, gearbox ratio 97 and inertias come from Tables I and III. At 5 seconds the active-power request increases by 20% of 1.8 MW. Only the three registered Table III quantities below count. The archive uses ±0.001 rad/s, with no confirmed registration date.

| Case | Table III | 416.7 µs | 208.3 µs | Continuous |
|---|---:|---:|---:|---:|
| k = 0.72, positive zero | 0.048 | 0.047945 | 0.047946 | 0.047937 |
| k = 0.72, stable pole magnitude | 0.048 | 0.047933 | 0.047934 | 0.047937 |
| k = 1.08, stable pole magnitude | 0.096 | 0.095863 | 0.095866 | 0.095874 |

## Feedback path and independent calculation

In the bound runs we use a single low-speed equivalent inertia J = Jm + N² Je. Let x be the speed deviation normalized to optimum speed, Ω the optimum shaft speed, and W the wind power incident on the rotor. The incremental energy equation is J Ω² × 0.8 × dx/dt = W × 0.36 × x − ΔPe. The controller requests ΔPref + k W x. The coefficients use the limiting speed and the derivative in Eq. (23). This is the linear estimate behind Table III. The state is not a prediction of absolute blade speed.

Measured branch currents and grid voltages determine Pe. The power feeds the rotor equation. Its speed changes the controller reference. A sampled rotating-frame regulator closes the current loop around a three-phase average bridge. The stiff DC source, 690 V bus, 60 Hz, RL interface and 1.2 kHz control clock are independent implementation choices for testing the power command. No paper pole or zero is assigned to the two wind circuits under test.

Reconstruct electrical power by summing the three phase products. Fit a two-second sample transition between 7 s and 99 s, then repeat at one-second intervals in a shorter window. Locate the zero by finding where the Laplace-weighted area of the step response vanishes. After 100 s continue the fitted slow exponential and its offset for the tail. The separate continuous calculation uses the mechanical parameters, with no fit. It yields z = 0.047937 rad/s, close to the tabulated 0.048. The rounded coefficient in Eq. (24), taken literally at 8 m/s, gives 0.0464. We did not substitute that rounded approximation for Table III.

## Additional runs

The controller clock, wind speed, gain interpretation, estimated wind, power lag, input amplitude and sign are varied separately. The upstream model uses 1.2231 kg/m³. The corresponding continuous zero is 0.047863 rad/s. The four rotor runs add a fifth-order fit to the fixed-pitch curve, torque rate limiting, a 0.1 s actuator and optional low-speed protection. The fit is independent and limited to speed ratios 0.6–1.1. Its maximum absolute coefficient error on the sampled nodes is 0.0044. The threshold is a trigger, not a hard clamp.

Two local cases use separate averaged electrical interfaces for wind and hydro at one bus. The wind command implements the dynamic split in Eqs. (27)–(34) using the published 0.048 rad/s design value. The hydro path implements the reduced cascade H1 K1. A 0.5 Hz input step requests a 10 MW eventual increase. This is a response to a frequency command, without simulating grid frequency dynamics. The measured total at 100 s is about 9.974 MW above baseline. These cases cannot count toward Table III. They do not reproduce the original nonlinear Simscape transients.

Run python3 analyze_release.py with NumPy and SciPy for the independent references. Add --replay with PHIL configured below to remeasure all projects. Source hashes and the upstream revision are recorded in protocol.json. The original paper, source code from other projects, blade table and archived waveforms are excluded.

[Paper](https://doi.org/10.1109/tpwrs.2021.3104905) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
