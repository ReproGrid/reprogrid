# Closed-loop workbench study

A physical switch and 5-ohm load excite the three-section line. The 10 Hz, 0.5% gate has its envelope zero at 2000 Hz. The measured current valley also reaches 2000 Hz on both grids with a 16:1 ratio. A 1770 V four-quadrant rectifier with SOGI–PLL and cascaded feedback receives separate phase probes at all 150 frequencies. Independent 54/46 Hz injections predict an unseen mixed-sideband voltage with about 0.00019% relative error.

The original injection transformer ratio and snubber are unknown. At 8:1 the current valley is 1980/1990 Hz on the two grids. Rotating only the phase at 54 Hz gives a physical sideband current-matrix condition number of about 524,000 and 81% error on the mixed holdout. The original PLL realization, DSP code and hardware data remain unavailable. The sustained 4/5 Hz oscillations after the grid-inductance change were not reproduced.

三段牵引网络由实接开关及 5 Ω 激励。原 10 Hz、0.5% 门控包络零点为 2000 Hz；16:1 变比下实际电流谷值在两步长均为 2000 Hz。实接 1770 V 四象限列车、SOGI–PLL 及电压电流双环，在 1–150 Hz 逐频进行两相位注入。54/46 Hz 使用两独立边带时，混合波形的电压预测相对误差约 0.00019%。

原激励变比及缓冲参数未给定。8:1 实际谷值在原/半步长分别为 1980/1990 Hz。54 Hz 仅旋转注入相位时，物理边带电流矩阵条件数约 5.24×10⁵，混合信号误差约 81%；这限定两次同频注入的适用条件。原 PLL、DSP 实现与硬件记录缺失，线路电感切换后原 4/5 Hz 持续振荡未重现。

Tables I–IV three-section traction catenary, switched secondary load and single-phase four-quadrant rectifier. Run python analyze_release.py with NumPy and REBUILDIEEE_EMT_STUDIO. Run python analyze_release.py --sweep 0 150 to regenerate 301 probe runs per grid.

[Paper](https://doi.org/10.1109/tpel.2018.2836660) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
