# Impact of Virtual Inertia on DC Grid Stability With Constant Power Loads

[Paper DOI](https://doi.org/10.1109/TPEL.2023.3243138)

原单机与三并机直流 CPL、串联 L/R 与输出虚拟惯性。

此范围的 3 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 最优滤波带宽 | Table II / Fig. 7 | 715 | 715.5154 | rad/s | 1 | 原文方程或参数 |
| 最大惯性对应带宽 | Table II / Fig. 7 | 357 | 357.7577 | rad/s | 1 | 原文方程或参数 |
| 125 rad/s 条件下的电容下界 | Table II / Fig. 7 | 20.6 | 20.631929 | mF | 0.07 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 负荷内部动态和传感器存在缺参。三并机另存。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
