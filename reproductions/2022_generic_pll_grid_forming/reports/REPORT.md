# Generic PLL-Based Grid-Forming Control

[Paper DOI](https://doi.org/10.1109/TPEL.2021.3106045)

同文 PSC 和 PLL 构网两控制器、50→49 Hz 原电网频偏，比较同一接入节点。

同一源拓扑的功率差异量小，弱网变化列在敏感性。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 统一控制和 PSC 的功率 RMS 差小于 0.01 pu | Fig. 5 / 原 SCR=1 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原 PLL 采样内环及采集路径未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
