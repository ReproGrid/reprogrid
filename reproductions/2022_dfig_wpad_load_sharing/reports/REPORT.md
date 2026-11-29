# Decentralized Grid-Forming Control Strategy and Dynamic Characteristics Analysis of High-Penetration Wind Power Microgrids

[Paper DOI](https://doi.org/10.1109/TSTE.2022.3189529)

原文 DFIG、BESS 两支路和下垂，重算增量频率及两台平均功率。

频偏接近公布量级，功率分担随充电工作点变化。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 2 kW 阶跃的稳态频偏 | 实验功率阶跃 | 0.012 | 0.012493663 | Hz | 0.001 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- BESS 是否充电、三相线损及 DFIG 内环采样不完全公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
