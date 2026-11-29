# Large-Signal Grid-Synchronization Stability Analysis of PLL-Based VSCs Using Lyapunov's Direct Method

[Paper DOI](https://doi.org/10.1109/TPWRS.2021.3089025)

原 PLL 摆动方程、预/故障/清故障三支方程，正向越界与后故障稳定流形交叉复算。

原表能量和四个清除判断可以复核。与全开关装置的差异未量化。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 80 ms 的 Lyapunov 值 | 故障清除比较表 | 0.2974 | 0.30179506 |  | 0.01 | 原文方程或参数 |
| 80 ms 时保持同步 | 故障清除比较表 | True | True |  | – | 原文方程或参数 |
| 110 ms 的 Lyapunov 值 | 故障清除比较表 | 0.5496 | 0.54955423 |  | 0.01 | 原文方程或参数 |
| 110 ms 时保持同步 | 故障清除比较表 | True | True |  | – | 原文方程或参数 |
| 130 ms 的 Lyapunov 值 | 故障清除比较表 | 0.7318 | 0.72916613 |  | 0.01 | 原文方程或参数 |
| 130 ms 时保持同步 | 故障清除比较表 | True | True |  | – | 原文方程或参数 |
| 140 ms 的 Lyapunov 值 | 故障清除比较表 | 0.8199 | 0.81443231 |  | 0.01 | 原文方程或参数 |
| 140 ms 时保持同步 | 故障清除比较表 | False | False |  | – | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 结论限于原文的降阶电气模型。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
