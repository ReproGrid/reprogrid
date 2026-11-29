# Collaborative Voltage Unbalance Elimination in Grid-Connected AC Microgrids With Grid-Feeding Inverters

[Paper DOI](https://doi.org/10.1109/TPEL.2020.3039337)

原文五台逆变器、低电压节点的负序注入与均流通信。

均流方向、相序和精确/近似根分别记录。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 均流使能后五台的负序电流极差 | Fig. 9(b) | 0 | 8.4902075e-06 | A | 0.1 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实验负序扰动幅值、滤波与实际负荷开关未知。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
