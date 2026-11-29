# Extremum-Seeking Adaptive-Droop for Model-Free and Localized Volt-VAR Optimization

[Paper DOI](https://doi.org/10.1109/TPWRS.2021.3093831)

按原四母线和平衡假设，保留原 IEEE 基础线路与无功极值搜索。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 自适应策略减少电压越界 | 四母线应用 / 自适应 Volt–VAR | True | True |  | – | 缺参基准 |
| 自适应策略降低平均技术损耗 | 四母线应用 / 自适应 Volt–VAR | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原相间不平衡、PV 与原日内扰动的时间序列缺失，按离散代表性负荷跟踪。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
