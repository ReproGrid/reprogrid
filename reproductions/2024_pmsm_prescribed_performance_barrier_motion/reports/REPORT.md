# Prescribed Performance Motion Control: A Control Barrier Function Approach

[Paper DOI](https://doi.org/10.1109/TIE.2024.3384527)

按原 PMSM、PPC 包络和 CBF 电流约束，原 1 kHz 下重跑。

此范围的 3 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Case I CBF 峰值不超限 | 原 10 A 电流约束 | True | True |  | – | 缺参基准 |
| Case II CBF 峰值不超限 | 原 10 A 电流约束 | True | True |  | – | 缺参基准 |
| Case III CBF 峰值不超限 | 原 10 A 电流约束 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 未取得台架动态负载、限制器实际电流采样。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
