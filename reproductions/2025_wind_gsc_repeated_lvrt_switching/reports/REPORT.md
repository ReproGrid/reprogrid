# Dynamic Modeling and Stability Analysis for Repeated LVRT Process of Wind Turbine Based on Switched System Theory

[Paper DOI](https://doi.org/10.1109/TPWRS.2024.3504267)

原风机网侧电流 PI、端口电压和两模式混合系统，独立解两个平衡点。

此范围的 6 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 子系统 1 id | Fig. 5–7 / 两个子系统平衡点 | 1 | 1 | pu | 0.006 | 稳定平衡点与开关口径 |
| 子系统 1 iq | Fig. 5–7 / 两个子系统平衡点 | 0 | 0 | pu | 0.006 | 稳定平衡点与开关口径 |
| 子系统 1 V | Fig. 5–7 / 两个子系统平衡点 | 0.79 | 0.791137 | pu | 0.006 | 稳定平衡点与开关口径 |
| 子系统 2 id | Fig. 5–7 / 两个子系统平衡点 | 1 | 1 | pu | 0.006 | 稳定平衡点与开关口径 |
| 子系统 2 iq | Fig. 5–7 / 两个子系统平衡点 | -0.11 | -0.11208674 | pu | 0.006 | 稳定平衡点与开关口径 |
| 子系统 2 V | Fig. 5–7 / 两个子系统平衡点 | 0.84 | 0.84395663 | pu | 0.006 | 稳定平衡点与开关口径 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原继电器滞环和更新时间未披露，零停留与带滞环分开，保留重切换周期。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
