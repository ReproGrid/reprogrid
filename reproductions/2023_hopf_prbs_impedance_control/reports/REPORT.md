# Enhancing Performance of Andronov-Hopf Oscillator-Based Grid-Forming Converters in Microgrids With Non-Invasive Online Impedance Estimation

[Paper DOI](https://doi.org/10.1109/TSG.2023.3260721)

原单变流器网阻抗 PRBS 注入、原时钟与同等窗口重算。

独立 DFT 的 R、X 对照及印刷多项式周期单列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 辨识电阻 | 原 PRBS 估计场景 | 0.585 | 0.57240364 | Ω | 0.025 | 缺参基准 |
| 辨识电抗 | 原 PRBS 估计场景 | 0.935 | 0.89935327 | Ω | 0.04 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原环境噪声、仪器和离散序列初态未取得。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
