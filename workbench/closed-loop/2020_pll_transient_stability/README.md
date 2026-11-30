# Closed-loop workbench study

The native converter, sensed dq current loops, grid and adaptive PLL replay fault entry at 2.5 s and clearing at 3.1 s. Frequency and angle windows are compared with Figs. 15–16. Pre-fault current is about 0.998/0.0003 pu. For the stated low-resistance example Eq. (20) gives 1.428 Hz/s, below the specified 2.5 Hz/s floor, confirmed by two derivations and a separate RC instrument.

The reported 0.695 critical damping misses the original ±0.015 gate. The continuous reduced model gives 0.39104 and the finite current-loop first-slip transition lies between 0.33 and 0.34 on the tested grids. Prefilter gains, current slew and sampled implementation affect results. Larger disturbances can still trigger the adaptive relay. Original hardware remains unverified.

按 2.5 s 投入、3.1 s 切除故障，工作台重建了三相变流器、电网、dq 电流环及自适应 PLL，并对照图 15–16 的频率和相角。故障前电流约为 0.998/0.0003 pu。对文中低电阻算例，式 (20) 换算为 1.428 Hz/s，低于同段要求的 2.5 Hz/s 下界；两种推导与独立 RC 电路均支持这一结论。

原文临界阻尼 0.695 尚未通过 ±0.015。连续降阶模型给出 0.39104，有限电流环扫描在 0.33–0.34 之间发生首次滑移与恢复的转换。滤波、内环、故障电流斜率、采样和台架固件尚有缺口。较大扰动仍可触发自适应切换，实验硬件未验证。

Tables I–III, Figs. 9 and 13–19. Two balanced and two asymmetrical dips, a harmonic grid, dimensional scale variants, DC-link and sensed current PI, original fault and clearance times. Independent pulse/RC threshold calibration.

[Paper](https://doi.org/10.1109/tpel.2019.2937942) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 cycle_rate.py` to verify the angular and cyclic threshold calculations. Use `python3 analyze_release.py manuscript.pdf` for numerical windows in Figures 15 and 16 and see [derivation and operating points](THEOREM.md).
