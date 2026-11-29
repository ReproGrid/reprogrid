# Synchronization Instability of Inverter-Based Generation During Asymmetrical Grid Faults

[Paper DOI](https://doi.org/10.1109/TPWRS.2021.3098393)

原故障加原相序与双 PLL 相位方程，独立求可行平衡的极限。

12 个理论上界单列，表中的实验列留给原始波形。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 故障 1 方向 1 的电流上界 | Table IV 理论电流上界 | 1.42 | 1.4211004 | pu | 0.01 | 原文方程或参数 |
| 故障 1 方向 2 的电流上界 | Table IV 理论电流上界 | 1.1 | 1.100699 | pu | 0.01 | 原文方程或参数 |
| 故障 1 方向 3 的电流上界 | Table IV 理论电流上界 | 0.54 | 0.53914581 | pu | 0.01 | 原文方程或参数 |
| 故障 1 方向 4 的电流上界 | Table IV 理论电流上界 | 0.41 | 0.41741249 | pu | 0.01 | 原文方程或参数 |
| 故障 2 方向 1 的电流上界 | Table IV 理论电流上界 | 0.76 | 0.76750633 | pu | 0.01 | 原文方程或参数 |
| 故障 2 方向 2 的电流上界 | Table IV 理论电流上界 | 0.59 | 0.59636131 | pu | 0.01 | 原文方程或参数 |
| 故障 2 方向 3 的电流上界 | Table IV 理论电流上界 | 0.92 | 0.92427032 | pu | 0.01 | 原文方程或参数 |
| 故障 2 方向 4 的电流上界 | Table IV 理论电流上界 | 0.71 | 0.71630302 | pu | 0.01 | 原文方程或参数 |
| 故障 3 方向 1 的电流上界 | Table IV 理论电流上界 | 0.94 | 0.93915985 | pu | 0.01 | 原文方程或参数 |
| 故障 3 方向 2 的电流上界 | Table IV 理论电流上界 | 0.72 | 0.72897217 | pu | 0.01 | 原文方程或参数 |
| 故障 3 方向 3 的电流上界 | Table IV 理论电流上界 | 1.13 | 1.131751 | pu | 0.01 | 原文方程或参数 |
| 故障 3 方向 4 的电流上界 | Table IV 理论电流上界 | 0.87 | 0.87587349 | pu | 0.01 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 故障起始角、网侧对称分量手段和实测电流削顶未完整公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
