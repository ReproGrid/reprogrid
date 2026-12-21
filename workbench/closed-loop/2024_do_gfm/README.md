# Closed-loop workbench study

Fig. 9 ramps grid frequency from 50 to 49 Hz over 0.2–0.7 s. Three inductor currents feed the disturbance observer and bridge control in Eqs. (13) and (18). With a lossless 0.15 pu filter, grid power averaged over 1.2–1.3 s is 0.61072 and 0.61056 pu on the two grids. Both meet the retained ±0.025 pu tolerance around the reported approximate 0.60 pu. Independent continuous equilibrium gives 0.61327 pu.

One steady-state comparison only. The 5 kHz switching-function bridge gives 0.61272 pu. With outward current and assumed series resistance of 0.05 pu, adding or subtracting Ri gives 0.61057 or 0.53209 pu. Subtraction also shifts initial power. Controller code and measured resistance are needed to identify the rig convention. Other figures, device losses and hardware remain unverified.

图 9 的电网频率从 0.2 s 到 0.7 s 由 50 降至 49 Hz。三相电感电流反馈至扰动观测器，控制器按式 (13)、(18) 驱动变流桥。按无损模型和 0.15 pu 电感测量 1.2–1.3 s 的电网有功，主步长与半步长分别为 0.61072 和 0.61056 pu，均在原文约 0.60 pu 的复现容差 ±0.025 pu 内。独立连续解为 0.61327 pu。

仅计一次稳态对照。另测 5 kHz 开关函数桥得 0.61272 pu。按变流器向电网送电的电流方向，假设串联电阻为 0.05 pu，指令加、减 Ri 分别得 0.61057、0.53209 pu，后一工况初始功率也偏低。需原控制代码和实测电阻才能确定台架口径。未验证全部图、开关器件损耗或硬件。

Fig. 9 · 0.5 pu initial power, L = Lhat = 0.15 pu, 50 to 49 Hz from 0.2 to 0.7 s. Measured grid power uses three phase voltages and currents on the 400 V line-to-line RMS and 18 A phase RMS bases. Run python3 analyze_release.py with NumPy and SciPy for the independent stationary solution. To recompute measured power run node replay.cjs --trace-project lossless.peproj.json --trace-out traces and then python3 analyze_release.py traces. The original tolerance was ±0.030 pu. The comparison retains the tighter archived ±0.025 pu. Each supplementary test changes one implementation choice from the lossless case except the signed Ri pair, which also includes a 0.05 pu line resistance.

[Paper](https://doi.org/10.1109/tpel.2024.3433503) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
