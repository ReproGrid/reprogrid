# Interaction Modeling and Stability Analysis of Grid-Forming Energy Storage System Based on SISO Transfer Functions

[Paper DOI](https://doi.org/10.1109/TSTE.2024.3471801)

原 PV 加 ESS 小系统、三种网强，对照电流采样和阻抗回比。

基线 PV 和并入 ESS 后的裕度判据各自保留。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| SCR=2.5 单 PV 的相位裕度为正 | Fig. 5 单 PV 与三电网 | True | True |  | – | 缺参基准 |
| SCR=6 单 PV 的相位裕度为正 | Fig. 5 单 PV 与三电网 | True | True |  | – | 缺参基准 |
| SCR=30 单 PV 的相位裕度为正 | Fig. 5 单 PV 与三电网 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 电池侧 PLL、初始功率与阻抗扫频实验未完全披露。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
