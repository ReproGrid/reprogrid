# A Fast Estimation of Initial Rotor Position for Low-Speed Free-Running IPMSM

[Paper DOI](https://doi.org/10.1109/TPEL.2019.2958101)

保留原 IPMSM 方波高频注入和转子参考坐标。

已核验给定 PI 增益的 PLL 相位穿越频率，另计算各角度的固定电感注入响应。原 Fig. 8 的电感饱和标记与极性判别实验不在此包的公开范围内。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| PLL 相位为 −45° 的频率 | PLL与 Fig. 8 | 11.9 | 11.881507 | Hz | 0.1 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原电感饱和曲线测量和逆变器叠加极性时序尚不完整。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
