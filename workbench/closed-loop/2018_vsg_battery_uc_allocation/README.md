# Closed-loop workbench study

A 3% load step on the 1 kW island gives a 49.8376 Hz frequency nadir, a 378.43 V physical rail nadir and a 0.3008 s capacitor inertia constant. All three registered comparisons pass on both grids. The capacitor supplies 29.27 W in the first 50–170 ms and the battery supplies an additional 30.08 W at 15–16 s.

The original inner gains, PWM delay, random PV trace and hardware records remain unknown. For an independently generated, rate-limited renewable input, the largest 200 ms battery change falls from 20.60 to 6.63 W. Initial load-shock peaks depend on DC-loop bandwidth; battery lifetime and hardware behavior remain untested.

在 1 kW 岛网中合上 3% 负荷，实接的双向电池支路、3.76 mF 超容、三相平均桥及反馈控制给出频率最低 49.8376 Hz、母线最低 378.43 V、超容惯量 0.3008 s，两步长均通过三个原登记对照。负荷切入后 50–170 ms 超容平均增供 29.27 W，15–16 s 电池增供 30.08 W。

原交流和直流内环系数、PWM 时延、图 9 随机光伏序列及原台架数据未提供。独立的同斜率可再生功率试验中，电池 200 ms 最大功率变化从 20.60 W 降至 6.63 W；冲击初期的电池峰值仍依赖直流环带宽，尚无寿命或硬件验证。

The 1 kW islanded 3-phase inverter and physical battery/UC rail implement the 3% load step, six load magnitudes, DC feedback alternatives and two identically seeded renewable injections. Set REBUILDIEEE_EMT_STUDIO and run python analyze_release.py with NumPy.

[Paper](https://doi.org/10.1109/tpel.2017.2759256) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
