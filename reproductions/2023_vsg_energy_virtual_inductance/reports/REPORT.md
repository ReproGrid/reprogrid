# A New Virtual Inductance Control Method for Frequency Stabilization of Grid-Forming Virtual Synchronous Generators

[Paper DOI](https://doi.org/10.1109/TIE.2022.3148749)

原 VSG、虚拟电感和三个网阻，求回比和全状态极点。

Fig. 3 的三类极点稳定性逐项核对。惯量与滤波改变继续扫。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Rg=0.8 Ω 的系统稳定 | Fig. 3 三个电网 Rg | True | True |  | – | 原文方程或参数 |
| Rg=1.2 Ω 的系统稳定 | Fig. 3 三个电网 Rg | False | False |  | – | 原文方程或参数 |
| Rg=1.6 Ω 的系统稳定 | Fig. 3 三个电网 Rg | False | False |  | – | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 完整数字实现及原台架电流测量链不明。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
