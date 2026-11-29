# Stability Analysis of Primary Plug-and-Play and Secondary Leader-Based Controllers for DC Microgrid Clusters

[Paper DOI](https://doi.org/10.1109/TPWRS.2018.2884876)

按原文分簇微网连接和控制增益计算 Fig. 6，将含线电感与准稳态线两类模型分开。

图 6 电压扰动的量级通过独立时间求解核查，报告列出线路建模的影响。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 负载电流改变时母线峰值偏差 | Fig. 6(a) 文字 | 0.05 | 0.057382985 | V | 0.02 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原图的开关边沿、电缆寄生和障碍瞬间采样没有公开工程。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
