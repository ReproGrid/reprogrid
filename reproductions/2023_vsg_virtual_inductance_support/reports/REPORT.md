# Grid Inertia and Damping Support Enabled by Proposed Virtual Inductance Control for Grid-Forming Virtual Synchronous Generator

[Paper DOI](https://doi.org/10.1109/TPEL.2022.3203049)

原变流器与阻感线路，重算虚拟电感的功率相位刚度、惯量和阻尼。

正阻尼效应在原范围可重算，等效惯量具有频率尺度依赖。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Lv=4.4 mH、ω=70 rad/s 时等效阻尼为正 | 虚拟电感下的等效阻尼 | True | True |  | – | 缺参基准 |
| Lv=4.4 mH、ω=100 rad/s 时等效阻尼为正 | 虚拟电感下的等效阻尼 | True | True |  | – | 缺参基准 |
| Lv=4.4 mH、ω=130 rad/s 时等效阻尼为正 | 虚拟电感下的等效阻尼 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 固件电压导数近似和参照角的时间序列缺失。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
