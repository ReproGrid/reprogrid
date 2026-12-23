# Closed-loop workbench study

At zero grid current, the grid-forming inverter in Figs. 8(a), 9(a) and 10(a) varies line reactance, droop gain and voltage-loop bandwidth separately. Measured currents and capacitor voltages close the three loops around an averaged three-phase bridge. Three sweeps share the starting point, giving 21 dominant pole markers at 19 settings. At 4 and 2 µs, real and imaginary coordinate errors stay below 0.0341 and 0.3005 Hz, within the archived limits of 0.10 and 0.35 Hz.

This test covers small-signal grid-forming poles only. At X = 0.10 pu the author marker reads 10.940 Hz and the 4 µs circuit gives 10.957 Hz. Zero excitation leaves the angle at zero. Increasing the initial perturbation from 5 to 20 µrad quadruples the amplitude. We chose 10 µrad for identification. The event states and excitation at 2.0 and 2.2 s in the original simulation remain unverified. Grid-following control, event amplitudes and hardware are outside this check.

图 8(a)、9(a)、10(a) 的构网逆变器在零网侧电流下，分别改变线路电抗、下垂增益和电压环带宽。三相平均桥用实测电流和电容电压闭合电流环、电压环与下垂环。三组扫描共用起点，19 个不同工况对应作者图中 21 个主导极点标记。4 和 2 µs 两种步长下，实部与虚部的最大偏差约为 0.03404 和 0.30049 Hz，均低于原协议的 0.10 和 0.35 Hz。

本项只核对构网小信号极点。线路电抗为 0.10 pu 时，原图频率为 10.940 Hz，4 µs 步长复算为 10.957 Hz。零初扰时角度保持为零，初扰由 5 增至 20 µrad 时振幅增至四倍。辨识用的 10 µrad 初扰由我们设定，尚未重建原工程 2.0 和 2.2 s 切换瞬间的状态与激励。跟网控制、两次切换的波形幅值和硬件均不在这项验证内。

## Test and interpretation

The source is the [author supplement](https://github.com/Future-Power-Networks/Simplus-Grid-Tool/tree/8f73752332d6c2144570ac101e556f1859c06930). We read the positive-frequency member of the dominant pair in each Case2 GFM zoom panel. Coordinates are in Hz on both axes. The three 7-point sweeps start from a common setting. The original project protocol sets separate strict bounds on both coordinates. It assigns no amplitude pass rule to this experiment.

The circuit implements the linearized model of CalcSwingDroop at 50 Hz, 1 pu voltage and zero grid current. The filter has 0.05 pu reactance, 0.01 pu resistance and 0.02 pu shunt susceptance. Grid X/R is 5. The 500 Hz current loop, 15 Hz droop filter and factor of 20 on the voltage integrator follow that model. The analytical resistance differs from the time-domain simulation setting.

The phase legs represent perturbations on 1 V and 1 A bases. Two measured phases per quantity determine the balanced dq components. The PI loops drive the bridge, and measured grid current sets droop angle. In the local frame the infinite bus has an incremental q voltage equal to minus the angle deviation. The second set of averaged legs applies this coordinate transformation. Both bridges have ideal split rails. A 4 µs control clock approximates continuous feedback. Only the electrical integration step changes between grids.

## Repeat the measurement

Run `python3 analyze_release.py` with NumPy to cross-check the continuous state matrix and independently eliminated characteristic polynomial. Run `python3 analyze_release.py --replay` with PHIL configured as below to measure the angle responses and repeat the excitation test. Add `--sources DIR` with Pillow and the three original author PNGs for a fresh marker readout. The images are not redistributed. The script fits the dominant pair from 40 to 240 ms by a rank-four shift estimate without using either the markers or the continuous model as fitting inputs.

[Source coordinates, signed errors and step refinement](comparisons.json) · [Settings and source hashes](protocol.json)

[Paper](https://doi.org/10.1109/tpwrs.2022.3151851) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
