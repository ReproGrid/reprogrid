# Distributed Event-Triggered Control for Reactive, Unbalanced, and Harmonic Power Sharing in Islanded AC Microgrids

[Paper DOI](https://doi.org/10.1109/TIE.2021.3057018)

按原三 DG、整流谐波网、负序和 5/7 次电流，重跑原拓扑事件交换。

通讯降低方向已核对。逐节点的实验计数待精确触发条件。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 事件触发通信少于周期方法 | Figs. 15–18 / 通讯 | True | True |  | – | 缺参基准 |
| 实际最短间隔不小于解析下界 | Figs. 15–18 / 通讯 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实验门槛、线路损耗和 IO 时间戳缺失。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
