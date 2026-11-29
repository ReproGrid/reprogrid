# Large-Signal Stability of Phase-Balanced Equilibria in Single-Phase Grid-Forming Inverter Systems

[Paper DOI](https://doi.org/10.1109/TPEL.2023.3327234)

按六单相电源原三相馈线聚合和原相角耦合方程，计算正常、参数差与对称性。

三相自动排序的平衡角可核验，异参数相偏移另行记录。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 相组 B 相偏移 | 无不对称条件的三相角度 | 120 | 120 | ° | 1 | 原文方程或参数 |
| 相组 C 相偏移 | 无不对称条件的三相角度 | -120 | -120 | ° | 1 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原测试滤波与变压器短路阻抗的公差需确认。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
