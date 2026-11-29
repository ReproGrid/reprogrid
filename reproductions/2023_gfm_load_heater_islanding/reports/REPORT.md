# Grid-Forming Loads: Can the Loads Be in Charge of Forming the Grid in Modern Power Systems?

[Paper DOI](https://doi.org/10.1109/TSG.2022.3202646)

按原风机、直流储能与三阶段电热负荷，逐阶段能量平衡和实际电压建模。

能否供需平衡取决于电热负荷额定和输入电压，等效初值另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 孤岛稳态电热负荷吸收风电 | 原风机-电热负荷孤岛 | 0.8 | 0.8 | pu | 0.01 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 源热负荷控制器、风机直流环与负荷电压转换误差不完整。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
