# Blackbox Small-Signal Modeling of Grid-Connected Inverters in Asymmetrical Power Grids

[Paper DOI](https://doi.org/10.1109/TPEL.2023.3296786)

按原负序传函及读回电压阶跃计算两轴电流。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 负序 d 轴有可检出的持续响应 | Fig. 9–10 / 第三次辨识试验 | True | True |  | – | 缺参基准 |
| 负序 q 轴有可检出的持续响应 | Fig. 9–10 / 第三次辨识试验 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- Fig. 9 同步实验原始输入输出和其余耦合通道不齐。幅值的读图敏感性已留存。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
