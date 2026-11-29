# Design of Power Hardware-in-the-Loop Simulations for Integrated Starter–Generator Systems

[Paper DOI](https://doi.org/10.1109/TTE.2018.2881052)

原文双变流器电机模拟器与电流环，扫六组内环设计。

交越和带宽可核查，外环仍受延迟和内环与目标频率的比值限制。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 原机 CUT 电流环交越 | Fig. 11 / Sec. IV | 350 | 349.91625 | Hz | 3 | 按原设计工况 |
| ISGE 内环带宽设计 | Fig. 11 / Sec. IV | 1100 | 1097.4192 | Hz | 5 | 按原设计工况 |
| 1100 Hz ISGE 条件下 CUT 电流环交越偏离 < 5% | Fig. 11 / Sec. IV | True | True |  | – | 按原设计工况 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 电流台架频响原文件、逆变器延迟实测和机械耦合细节未齐。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
