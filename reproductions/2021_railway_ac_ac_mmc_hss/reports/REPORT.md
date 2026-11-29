# Impedance Modeling and Stability Analysis of AC/AC Modular Multilevel Converter for Railway System

[Paper DOI](https://doi.org/10.1109/TTE.2020.3043819)

原 AC/AC MMC 及 16⅔ Hz 侧，按支路子模块能量计算周期稳态。

保留 2、4、6 次幅值和负荷敏感性。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 电容电压主要偶次分量 2、4、6 均出现 | Fig. 5 / 三组边带 | True | True |  | – | 公开拓扑与负载假设 |
| 理想平衡的奇次分量近似为零 | Fig. 5 / 三组边带 | True | True |  | – | 公开拓扑与负载假设 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 铁路真实负荷与 MMC 采样内环未披露。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
