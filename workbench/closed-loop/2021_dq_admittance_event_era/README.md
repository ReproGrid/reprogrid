# Closed-loop workbench study

An averaged three-phase bridge, DC-link capacitor, filter and weak grid close the voltage loops, dq current PIs and PLL. The 0.5% DC voltage reference step at 1 s excites a growing 5.230 Hz mode within the registered 5.0 ± 0.35 Hz tolerance. The original test grid also receives separate 0.001 pu d/q voltage steps. Four measured current responses at 2.5 kHz drive a tenth-order ERA fit.

The weak-grid PCC voltage spans 0.280 pu at 1.70–1.98 s versus approximately 0.022 pu in the source plot. The frequency and direction of growth pass, while the amplitude differs. Original initialization, DC power measurement and raw traces remain open. Switching harmonics and hardware are outside this sampled averaged implementation.

原三相平均桥、直流电容、滤波支路和弱网闭合两个电压外环、电流 PI 和 PLL。1 s 提高直流电压给定 0.5%，实测弱网振荡 5.230 Hz，落在原登记的 5.0 ± 0.35 Hz 内，包络增长。另在原测试网分别对 d/q 轴施加 0.001 pu 电压阶跃，以 2.5 kHz 四通道电流重跑十阶 ERA。

弱网 1.70–1.98 s 的 PCC 电压峰峰值为 0.280 pu，原图约 0.022 pu。增长方向和频率通过，幅值存在差异。直流母线实际功率测点、原模型初值和逐点波形未公布。独立采样实现不覆盖开关谐波或硬件。

Three-phase lossless averaged bridge and physical DC-link capacitor, R/L filter, grid and 60 Hz source. Sampled dq current PIs, PCC/DC outer PIs and PLL; pre-event periodic operating point, 0.5% DC voltage reference step at t=1 s.

[Paper](https://doi.org/10.1109/tpwrs.2020.3040360) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
