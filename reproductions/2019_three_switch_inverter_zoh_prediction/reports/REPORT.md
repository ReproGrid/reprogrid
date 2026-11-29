# Three-Switch Three-Phase Inverter With Improved DC Voltage Utilization

[Paper DOI](https://doi.org/10.1109/TIE.2018.2829680)

原三开关、储能和公共中点，按物理 ZOH 及论文印刷状态矩阵分别传播。

此范围的 1 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 线电压峰值／直流电压理论利用率 | 三开关拓扑与电压利用率 | 1 | 1 |  | 0.002 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 控制滚动时域的代价归一化、实际开关寄生和换流时钟缺失。保留两套 25 μs 轨迹差。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
