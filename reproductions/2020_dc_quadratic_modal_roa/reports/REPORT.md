# New Analysis Framework for Transient Stability Evaluation of DC Microgrids

[Paper DOI](https://doi.org/10.1109/TSG.2020.2964583)

按原文给出的复模态系数和初值正向求解。实域转换式分别重算。

两组电压初值和两个阶跃方向的归宿获得支持，坐标表达式差异与可达域记录在结果。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| v295 电压阶跃的模态轨迹 | Fig. 8 | return | return |  | – | 原文参数 |
| v285 电压阶跃的模态轨迹 | Fig. 8 | escape | escape |  | – | 原文参数 |
| r13_eq20_table | Fig. 11 | return | return |  | – | 原文方程与坐标变体 |
| r13_eq21_table | Fig. 11 | return | return |  | – | 原文方程与坐标变体 |
| r10 | Fig. 11 | escape | escape |  | – | 原文方程与坐标变体 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原全开关仿真的特定限幅与切换保护未公开，暂态结论限于给出的模态方程。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
