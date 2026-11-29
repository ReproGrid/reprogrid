# An Improved Virtual Inertia Control for Three-Phase Voltage Source Converters Connected to a Weak Grid

[Paper DOI](https://doi.org/10.1109/TPEL.2018.2885513)

按原直流电压惯量与单变流器弱网回比，独立块和多项式重算。

源频域原值可核对，延时和惯性系数的变化范围另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 增益裕度 | 弱网原工况裕度 | 4.35 | 4.345177 | dB | 0.08 | 原文方程或参数 |
| 相位裕度 | 弱网原工况裕度 | 34.1 | 34.046611 | ° | 0.2 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 台架的阻抗与源数据待原开关工程验证。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
