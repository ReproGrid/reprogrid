# Is Using A Complex Control Gain in Three-Phase FLLs Reasonable?

[Paper DOI](https://doi.org/10.1109/TIE.2019.2903748)

原相量 ROGI-FLL 与独立坐标状态实现。

此范围的 2 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 频偏峰值 | 电压跌落、复增益 ROGI | 1.74 | 1.732216 | Hz | 0.04 | 原文方程或参数 |
| 相角误差峰值 | 电压跌落、复增益 ROGI | 5.8 | 5.7520104 | ° | 0.15 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原实验采集、起始相位与实际噪声不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
