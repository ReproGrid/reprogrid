# Zero Dynamic DC-Link Voltage Control for Current Source Converter Under Grid Disturbances

[Paper DOI](https://doi.org/10.1109/TPEL.2021.3099622)

按原 CSC、直流负载及 60→50 V 扰动，分别执行理想前馈和延迟调制。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 理想前馈下直流偏差 | Fig. 12 / CSC 电网跌落实验 | 0 | 0 | V | 0.1 | 缺参基准 |
| 采样前馈下直流偏差 | Fig. 12 / CSC 电网跌落实验 | 0 | 0.10596925 | V | 0.15 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原调制辨识误差和 CPL 实现未公布。偏差容差取正文所用 1 V 读数的一小部分。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
