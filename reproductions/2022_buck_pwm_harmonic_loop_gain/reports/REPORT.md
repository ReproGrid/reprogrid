# Accurate Loop Gain Modeling of Digitally Controlled Buck Converters

[Paper DOI](https://doi.org/10.1109/TIE.2021.3050389)

原 Buck 开关沿、ADC 采样与平均模型。

此范围的 4 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 标称交越 | Figs. 7, 14 PWM 谐波回比 | 700 | 684.97648 | Hz | 25 | 原文方程或参数 |
| 标称相位裕度 | Figs. 7, 14 PWM 谐波回比 | 40 | 39.008351 | ° | 2 | 原文方程或参数 |
| 原 0.636 占空的开关模型不稳定 | Figs. 7, 14 PWM 谐波回比 | True | True |  | – | 原文方程或参数 |
| 原 0.636 占空的平均模型稳定 | Figs. 7, 14 PWM 谐波回比 | True | True |  | – | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 传感器相位和实际 DSP 更新偏差按 0.03 周期敏感性。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
