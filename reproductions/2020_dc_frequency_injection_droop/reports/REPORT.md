# Decentralized Droop Control in DC Microgrids Based on a Frequency Injection Approach

[Paper DOI](https://doi.org/10.1109/TSG.2019.2911213)

原文频率注入式双直流变流器，独立重算相量和均流平衡。

原工况的频率与均流可以独立对照。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 1.8 kW 工况 resistor 的频率 | Fig. 8(c) / Case I | 49.1 | 49.101012 | Hz | 0.015 | 原文参数及负荷变体 |
| 1.8 kW 工况 cpl 的频率 | Fig. 8(c) / Case I | 49.1 | 49.098985 | Hz | 0.015 | 原文参数及负荷变体 |
| 双机输出电流 1:2 分担 | Fig. 8(a) | 2 | 2 |  | 0.03 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实验内环频率生成与测量口径未发布，非对称线路单列。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
