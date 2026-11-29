# Passivity-Based Decentralized Criteria for Small-Signal Stability of Power Systems With Converter-Interfaced Generation

[Paper DOI](https://doi.org/10.1109/TPWRS.2022.3192302)

按单 VSC 线路、额定和两工况组成原端口增量模型。

低频条件通过时，高频无源裕度仍受原端口定义及滤波影响。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| VSC 出口下界达到 0.4 pu | 低频无源供给条件 | True | True |  | – | 缺参基准 |
| STATCOM 出口下界达到 0.4 pu | 低频无源供给条件 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 相位估计器交越和变压器等效损耗未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
