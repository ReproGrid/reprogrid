# On Power Control of Grid-Forming Converters: Modeling, Controllability, and Full-State Feedback Design

[Paper DOI](https://doi.org/10.1109/TSTE.2023.3271317)

原单机 GFM、5 kW 功率环与线路，用原发布矩阵的闭环增益与积分仿真。

工作点和全部雅可比元素对照。各整定的峰值另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| δ0 | Eq. (49) 及 Table II | 0.0491 | 0.049139773 | rad | 0.0001 | 原文方程或参数 |
| V0 | Eq. (49) 及 Table II | 0.9996 | 0.99959285 | pu | 0.0001 | 原文方程或参数 |
| 功率雅可比 1 | Eq. (49) 及 Table II | 10.1695 | 10.166866 |  | 0.006 | 原文方程或参数 |
| 功率雅可比 2 | Eq. (49) 及 Table II | 0.5002 | 0.50020366 |  | 0.006 | 原文方程或参数 |
| 功率雅可比 3 | Eq. (49) 及 Table II | 0.5 | 0.5 |  | 0.006 | 原文方程或参数 |
| 功率雅可比 4 | Eq. (49) 及 Table II | 10.1899 | 10.1873 |  | 0.006 | 原文方程或参数 |
| 第三极点 | Eq. (49) 及 Table II | -20 | -19.998214 | s⁻¹ | 0.03 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原实物切换记录不可得，极点可用公开原方程核查。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
