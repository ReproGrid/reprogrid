# Ensuring Transient Stability With Guaranteed Region of Attraction in DC Microgrids

[Paper DOI](https://doi.org/10.1109/TPWRS.2022.3167315)

同样单母线 CPL 与串联网络，独立求正不变域及工作点阈值。

稳态点、数值边界和证书边界并列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 证书给定源电压 | 300 W 单母线证书 | 64.8 | 64.774247 | V | 0.15 | 原文方程或参数 |
| 数值稳定边界电压 | 300 W 单母线证书 | 59.4 | 59.638672 | V | 0.35 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 证书外的非线性模型不保证所有初始化。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
