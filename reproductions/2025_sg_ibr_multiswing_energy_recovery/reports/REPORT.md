# Multi-Swing Transient Stability of Synchronous Generators and IBR Combined Generation Systems

[Paper DOI](https://doi.org/10.1109/TPWRS.2024.3460421)

原一同步机、一并网变流器的多摆能量恢复。

此范围的 1 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 原 0.4 pu/s 工况有有限多摆轨迹 | Table II 阶跃 / 再加速 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- DIgSILENT 模型的恢复状态初值、物理阻尼及读图边界未公开。稳定裕度逐表只做范围核验。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
