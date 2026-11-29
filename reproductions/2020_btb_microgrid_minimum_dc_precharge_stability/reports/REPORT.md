# Interconnected Autonomous ac Microgrids via Back-to-Back Converters—Part II: Stability Analysis

[Paper DOI](https://doi.org/10.1109/TPEL.2020.2986695)

原两个背靠背直流母线接口与能量交换。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| bad 方向两电容临界电压 | 原两方向的 DC 预充电阈值 | 752.9 | 752.828 | V | 0.2 | 原文方程或参数 |
| good 方向两电容临界电压 | 原两方向的 DC 预充电阈值 | 733.7 | 733.65523 | V | 0.2 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 真实预充电限流与负载初态未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
