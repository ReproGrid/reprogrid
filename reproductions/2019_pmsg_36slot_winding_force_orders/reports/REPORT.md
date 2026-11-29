# Optimal Pole Number for Magnetic Noise Reduction in Variable-Speed Permanent Magnet Synchronous Machines With Fractional-Slot Concentrated Windings

[Paper DOI](https://doi.org/10.1109/TTE.2018.2886429)

按原文 36 槽及五种极数组合建立绕组相量及力波阶次。

绕组系数与 5 条槽配力波的频率量级获得支持。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 36 槽 40 极基波绕组系数 | Table I / Sec. II | 0.945214 | 0.94521364 |  | 5e-07 | 原文参数 |
| 额定工况槽配力波 1 | Table III | 57.6 | 57.6576 | Hz | 0.1 | 原文参数 |
| 额定工况槽配力波 2 | Table III | 115.3 | 115.3152 | Hz | 0.1 | 原文参数 |
| 额定工况槽配力波 3 | Table III | 461.3 | 461.2608 | Hz | 0.1 | 原文参数 |
| 额定工况槽配力波 4 | Table III | 518.9 | 518.9184 | Hz | 0.1 | 原文参数 |
| 额定工况槽配力波 5 | Table III | 576.5 | 576.576 | Hz | 0.1 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实测噪声声压对转子模态和阻尼敏感，有限元网格和原始声学数据未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
