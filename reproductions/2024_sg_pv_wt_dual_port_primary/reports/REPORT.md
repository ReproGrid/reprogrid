# Universal Dual-Port Grid-Forming Control: Bridging the Gap Between Grid-Forming and Grid-Following Control

[Paper DOI](https://doi.org/10.1109/TPWRS.2024.3381003)

原 SG/PV/WT 三种功率转换类型，按公布比例和稳态频率闭环重算。

负荷阶跃平衡逐工况核对；独立分担以及稳定性容差按场景。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| A 有功调节增量合计 | 原单频率区的 0.075 pu 扰动 | 0.075 | 0.075000105 | pu | 0.003 | 缺参基准 |
| B 有功调节增量合计 | 原单频率区的 0.075 pu 扰动 | 0.075 | 0.075000027 | pu | 0.003 | 缺参基准 |
| C 有功调节增量合计 | 原单频率区的 0.075 pu 扰动 | 0.075 | 0.074846702 | pu | 0.003 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原风机气动、PV 功率源和能量上下限只部分给出。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
