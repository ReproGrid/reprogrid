# Modular Vector Control of Multi-Three-Phase Permanent Magnet Synchronous Motors

[Paper DOI](https://doi.org/10.1109/TIE.2020.3026271)

原文九相 PMSM 的三组逆变桥和磁耦合，保留两种解耦和电压预算。

稳态扭矩可核验。原文主张的相间电流暂态效果在敏感性中另订。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| decoupled 工况末端转矩 | Sec. V | 12.5 | 12.500005 | N·m | 0.15 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 开关死区、原电流瞬态和实验工况未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
