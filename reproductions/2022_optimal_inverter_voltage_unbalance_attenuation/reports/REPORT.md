# On the Optimality of Voltage Unbalance Attenuation by Inverters

[Paper DOI](https://doi.org/10.1109/TSTE.2022.3163074)

原正负序网阻和 P/I 上限，用公开约束几何求最优。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Case B 剩余负序电压 | 最优负序方法 B/C | 0.15 | 0.15 | pu | 0.006 | 原文方程或参数 |
| Case C 剩余负序电压 | 最优负序方法 B/C | 0.169 | 0.16944474 | pu | 0.006 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 不同损耗与当前控制饱和建议采用明确边界。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
