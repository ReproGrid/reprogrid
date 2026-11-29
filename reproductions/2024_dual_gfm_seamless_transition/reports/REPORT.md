# Seamless Transition of Critical Infrastructures Using Droop-Controlled Grid-Forming Inverters

[Paper DOI](https://doi.org/10.1109/TIE.2023.3253946)

原双 GFM、480 V 母线、180 kW/80 kvar 负载和并离网联络。

频率与电压分项报告，两台电源功率另存，切换极值留待补仪器数据。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 频率 | 孤岛后额定稳态 | 60 | 60.010995 | Hz | 0.03 | 缺参基准 |
| PCC 线电压保持额定值±2% | 孤岛后额定稳态 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 完整并网相位触发和馈线初始状态不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
