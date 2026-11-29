# Large-Signal Impedance-Based Modeling and Mitigation of Resonance of Converter-Grid Systems

[Paper DOI](https://doi.org/10.1109/TSTE.2019.2903478)

原 dq 网侧和两音扰动，按源调制 500 V、100 μs，独立积分周期增益。

直接波形投影与印刷描述函数分别保存。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 开关受限时，按印刷描述函数仍能保持基波增益口径 | Eq. (10) / 800 Hz | True | True |  | – | 原方程与直接投影 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实际电流环物理相移、扰动幅度窗口和标定原始数据不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
