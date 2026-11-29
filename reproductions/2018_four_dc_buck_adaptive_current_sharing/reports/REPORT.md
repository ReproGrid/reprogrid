# A Decentralized Current-Sharing Controller Endows Fast Transient Response to Parallel DC–DC Converters

[Paper DOI](https://doi.org/10.1109/TPEL.2017.2714342)

原并联四 DC Buck、适应性下垂和不同母线储能。

此范围的 3 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 阶跃档 1 归算电流分担残差 | 原四路 Buck 平衡分担 | 0 | 7.81566e-06 | A·Ω | 0.001 | 缺参基准 |
| 阶跃档 2 归算电流分担残差 | 原四路 Buck 平衡分担 | 0 | 0.00025382594 | A·Ω | 0.001 | 缺参基准 |
| 阶跃档 3 归算电流分担残差 | 原四路 Buck 平衡分担 | 0 | 6.4042644e-05 | A·Ω | 0.001 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实验触发状态和负荷电阻时序未发布。残差以归算下垂误差衡量。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
