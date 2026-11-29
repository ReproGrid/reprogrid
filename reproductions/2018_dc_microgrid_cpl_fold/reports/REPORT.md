# Existence and Stability of Equilibrium of DC Microgrid With Constant Power Loads

[Paper DOI](https://doi.org/10.1109/TPWRS.2018.2849974)

原六节点直流潮流和恒功率分岔，直接按原物理参数解各负载点。

两个参考电压下的 12 个表值获得支持，折点范围另外记录。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 89.64 V 输入节点 1 | Table II | 43.57 | 43.574698 | V | 0.01 | 原文方程或参数 |
| 89.64 V 输入节点 2 | Table II | 43.49 | 43.491145 | V | 0.01 | 原文方程或参数 |
| 89.64 V 输入节点 3 | Table II | 47.24 | 47.238532 | V | 0.01 | 原文方程或参数 |
| 89.64 V 输入节点 4 | Table II | 56.59 | 56.591213 | V | 0.01 | 原文方程或参数 |
| 89.64 V 输入节点 5 | Table II | 44.33 | 44.325684 | V | 0.01 | 原文方程或参数 |
| 89.64 V 输入节点 6 | Table II | 52.05 | 52.052103 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 1 | Table II | 70.16 | 70.154861 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 2 | Table II | 65.99 | 65.985651 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 3 | Table II | 71.77 | 71.770937 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 4 | Table II | 84.23 | 84.232603 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 5 | Table II | 65.43 | 65.428447 | V | 0.01 | 原文方程或参数 |
| 135.51 V 输入节点 6 | Table II | 75.5 | 75.49834 | V | 0.01 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 全开关负荷保护的内部状态和夹持模型未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
