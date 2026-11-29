# A Battery/Ultracapacitor Hybrid Energy Storage System for Implementing the Power Management of Virtual Synchronous Generators

[Paper DOI](https://doi.org/10.1109/TPEL.2017.2759256)

原文 Battery/UC 两路 VSG 功率分配及 3% 阶跃，数值模型按直流电容能量方程保留非线性。

图 7 标出的两项最低值均落入本次容差。功率分流和大阶跃直流电压余量另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 频率最低点 | Fig. 7 | 49.83 | 49.836326 | Hz | 0.015 | 原文参数 |
| 直流端最低电压 | Fig. 7 | 377 | 378.26413 | V | 2 | 原文参数 |
| 电容等效惯性常数 | Table I / Eq. (5) | 0.3 | 0.3008 | s | 0.001 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原台架开关实现与图 9 的可再生功率原始文件未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
