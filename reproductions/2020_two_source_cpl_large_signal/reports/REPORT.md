# Large-Signal Stability Criteria in DC Power Grids With Distributed-Controlled Converters and Constant Power Loads

[Paper DOI](https://doi.org/10.1109/TSG.2020.2998041)

原双源加低压 CPL 的动态模型。

此范围的 4 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 800 W 时支路可稳定运行 | Table IV 插入 CPL | True | True |  | – | 原文方程或参数 |
| 805 W 时支路可稳定运行 | Table IV 插入 CPL | True | True |  | – | 原文方程或参数 |
| 810 W 时支路可稳定运行 | Table IV 插入 CPL | False | False |  | – | 原文方程或参数 |
| 825 W 时支路可稳定运行 | Table IV 插入 CPL | False | False |  | – | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 精确负荷开关过渡和元件 R/L 公差缺失。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
