# Closed-loop workbench study

The Table I R–L branches, two average bridges and measured-current feedback reproduce the frozen q-axis current-loop design in Fig. 11 and Section IV. The 350 Hz and 1100 Hz settings yield 349.92 Hz and 1097.42 Hz within the registered ±3 Hz and ±5 Hz. With the 1100 Hz emulator connected, CUT crossover is 362.96 Hz, 3.73% from the replayed original-machine value and within the registered ±5%.

An additional 50 μs of emulator modulation delay raises crossover deviation to 6.28% in a separate sensitivity case. Mechanical and dq coupling, the full three-phase switching controllers, actual DC link and DSP timing, and the bench traces remain unverified.

将表 I 的 R–L 支路、双平均桥和实测电流反馈接入工作台，核对 Fig. 11 与 §IV 的冻结 q 轴电流环。设计值 350 Hz 和 1100 Hz 分别测得 349.92 Hz 和 1097.42 Hz，均满足预登记的 ±3 Hz、±5 Hz。1100 Hz 模拟器接入后，被测变流器交越为 362.96 Hz，偏离原机复算值 3.73%，在预登记的 ±5% 内。

增加 50 μs 模拟器调制延时的独立灵敏度算例将偏差推至 6.28%。原机的机械与 dq 耦合、完整三相开关、实际母线与 DSP 时序、原台架录波仍待核验。

Table I q-axis R–L: 0.716 mH and 0.186 Ω for the original machine, 1.513 mH and 0.038 Ω for the interface. Eq. (4) uses a 9.952 μs current filter. CUT and ISGE effective computation and modulation delays follow the 5 kHz and 20 kHz periods in Eqs. (8)–(9). Average half bridges use an assumed split ±40 V rail for perturbation headroom. Both grids use a 1 μs controller clock. Open each named project for the sensor, PI, and bridge paths. To extract measured and independent return ratios with NumPy, run `node replay.cjs --trace-project isge-1100/isge-1100.peproj.json --trace-out traces` and `python3 analyze_release.py --case isge-1100 --traces traces`.

[Paper](https://doi.org/10.1109/TTE.2018.2881052) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
