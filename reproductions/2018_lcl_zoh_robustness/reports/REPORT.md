# Benchmarking of Stability and Robustness Against Grid Impedance Variation for LCL -Filtered Grid-Interfacing Inverters

[Paper DOI](https://doi.org/10.1109/TPEL.2017.2784685)

原 LCL、采样保持及有源阻尼，分别求三套滤波支路。

额定谐振可由公开电路重算，离散鲁棒域和实验内环仍需额外条件。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 滤波器 I 的谐振频率 | Table VI 三滤波工况 | 2510 | 2511.8977 | Hz | 15 | 原文方程或参数 |
| 滤波器 II 的谐振频率 | Table VI 三滤波工况 | 2340 | 2335.1766 | Hz | 15 | 原文方程或参数 |
| 滤波器 III 的谐振频率 | Table VI 三滤波工况 | 3980 | 3978.8736 | Hz | 15 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 采样更新和电流 PI 参数不全，负电阻/时延单独变化。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
