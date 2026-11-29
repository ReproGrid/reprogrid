# Cross-Forming Control and Fault Current Limiting for Grid-Forming Inverters

[Paper DOI](https://doi.org/10.1109/TPEL.2024.3500885)

按原变流器和故障线路复算隐式、显式与无限流的相位演化。

显式限流的峰值与给定的 1.1 pu 限流设定核对。独立计算的相位轨迹已归档，完整的原图轨迹未纳入公开包。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 显式限流时的峰值电流 | Fig. 13 切换与限流 | 1.1 | 1.1 | pu | 0.025 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原限流测试的传感相位与离散反馈未齐。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
