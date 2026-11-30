# Closed-loop workbench study

The four-leg prototype circuit and three-phase eighteen-leg simulation use the published electrical scales. Reallocating legs at requested level transitions with 100 µs current acquisition gives a measured switching-count ratio near 0.753, within 0.73 ± 0.20. The 50 ms modulation step changes the terminal from three to five levels. The eighteen-leg model measures current sharing and harmonic spectra.

The sorting clock, minimum pulse duration, bench load and device energy curves are unknown. Re-ranking every 5 µs gives a ratio near 0.029. Absolute per-leg Fig. 16 counts still differ. The simulated load of about 0.13 Ω and current command are inferred from Fig. 8. Energy proxies and original hardware remain separate.

按原表搭建四桥臂实验电路与三相十八桥臂仿真电路。四桥臂按电平变化分配器件、每 100 µs 读取电流时，实测开关次数比约 0.753，通过原 0.73 ± 0.20；50 ms 改调制度前后分别得到 3 和 5 个电平。十八桥臂复跑包含分流、谐波和电流反馈切换。

原排序时钟、门极最短脉宽、实验负载及器件能量曲线未公开。每 5 µs 持续重排时，次数比只有约 0.029。图 16 的逐桥臂绝对次数仍有差异。仿真负载约 0.13 Ω 和电流目标来自图 8 反推，损耗代理量及原台架均单列。

Figs. 4, 6–12 and 14–17; actual four-leg prototype circuit and three-phase eighteen-leg simulation. Original 60 V/5 kHz and 1000 V/3 kHz scale, inductances, current biases and 0.3→0.9 modulation levels.

[Paper](https://doi.org/10.1109/tie.2017.2767541) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
