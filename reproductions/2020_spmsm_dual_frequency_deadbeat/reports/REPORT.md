# An Improved Deadbeat Predictive Current Control With Online Parameter Identification for Surface-Mounted PMSMs

[Paper DOI](https://doi.org/10.1109/TIE.2019.2960755)

对两台公开的 SPMSM 分别重算离散电流、扰动观测和双轴参数更新。

原电频条件下可复核估计器对误差的方向，原图实测幅值仍缺测量源。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 低电频 在线辨识后 q 电流误差减小 | Figs. 10–11 | True | True |  | – | 缺参基准 |
| 高电频 在线辨识后 q 电流误差减小 | Figs. 10–11 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 台架转矩阶跃、逆变器压降加扰量和完整辨识增益未齐。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
