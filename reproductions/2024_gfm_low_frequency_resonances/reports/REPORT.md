# Low-Frequency Resonances in Grid-Forming Converters: Causes and Damping Control

[Paper DOI](https://doi.org/10.1109/TPEL.2024.3424296)

依原 LCL、网侧强度和有功滤波，对比全电磁模型与降阶状态。

9 Hz 主模态量级可得。无低通的局部极点及其他线路工况单列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| SCR=20 的主低频模式 | Fig. 7 | 9 | 9.5650243 | Hz | 0.65 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原滤波有效带宽和注入阻尼参数不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
