# Transient Stability of Power Systems Integrated With Inverter-Based Generation

[Paper DOI](https://doi.org/10.1109/TPWRS.2020.3033468)

原同步机与并行 IBR，按原 MAPA 功角计算可达边界并正向独立积分。

三种采用的清除工况逐项报告误差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 工况 A | A、B、C CCT | 0.264 | 0.26422582 | s | 0.0012 | 原文方程或参数 |
| 工况 B | A、B、C CCT | 0.328 | 0.32825025 | s | 0.0012 | 原文方程或参数 |
| 工况 C | A、B、C CCT | 0.241 | 0.24112517 | s | 0.0012 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原控制器饱和与电磁故障波形仍超出此降阶模型。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
