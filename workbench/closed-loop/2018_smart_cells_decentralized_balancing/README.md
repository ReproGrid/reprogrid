# Closed-loop workbench study

Each of three series battery cells detects switching edges from its own inductor voltage. Under the degree-scaled discrete update, 1024 gate ticks per period give a final 26.05 mA RMS current ripple and 7.45 mV peak-to-peak voltage on both integration grids, within 26 ± 4 mA and 6 ± 2 mV. Independently interpreting the Fig. 7 angles as carrier advance gives 25.94 mA and 5.77 mV from the full harmonic spectrum.

The aligned initial case gives 84.73 mA and 33.26 mV versus the reported 103 mA and 43 mV. The continuous radian equation and direct per-cycle radian update also miss the final 25 ms response. Firmware angle/time scaling, cell dynamics and SOC regulator gains remain unknown. This checks the Fig. 7 simulation; the long-duration balancing hardware experiment remains open.

三节串联电池各用自身电感电压识别开关边沿。将图 6 离散更新量按度换算时，1024 个门极时钟格的末段电流纹波为 26.05 mA RMS，电压纹波为 7.45 mV 峰峰值，两种积分步长均落在原登记的 26 ± 4 mA、6 ± 2 mV 内。独立傅里叶法将图 7 的角度解释为载波超前时，得到 25.94 mA 和 5.77 mV。

同步起始段为 84.73 mA 和 33.26 mV，未达到原文 103 mA 和 43 mV。连续时间弧度方程和直接逐周期弧度更新也未复现 25 ms 结果。原固件的角度与时间尺度、电池动态和 SOC 调节器增益未知。本篇核验图 7 仿真，未复建长期电芯均衡硬件实验。

Fig. 1 series battery switching branches and the Fig. 6 edge-based phase controller. Table I rated 4.19 V cells of 0.75, 1.20 and 3.00 Ah; three 100 µH inductors. Compare Fig. 7 at 20 kHz under original ±4 mA and ±2 mV bands.

[Paper](https://doi.org/10.1109/tpel.2017.2664922) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
