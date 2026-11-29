# Robust PLL Synchronization Unit for Grid-Feeding Converters in Micro/Weak Grids

[Paper DOI](https://doi.org/10.1109/TII.2022.3180074)

原 PLL 阻抗回比与增益相位联合扰动。

此范围的 3 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| DGM 下界 | 带内环滤波的磁盘裕度 | 0.79 | 0.7905279 |  | 0.02 | 缺参基准 |
| DGM 上界 | 带内环滤波的磁盘裕度 | 1.3 | 1.2649775 |  | 0.05 | 缺参基准 |
| DPM | 带内环滤波的磁盘裕度 | 13 | 13.345291 | ° | 0.5 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- PI 与辅助滤波实际离散口径缺失，标称采样环扫描。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
