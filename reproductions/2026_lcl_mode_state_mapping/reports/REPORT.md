# Ideally-Smooth Transition between Grid-Forming and Grid-Following Inverters based on State Mapping Method

[Paper DOI](https://doi.org/10.1109/TPEL.2026.3737970)

原 LCL、2 s 切换和 d/q 内部状态映射，单独测试保相角、保幅值与两者。

原稳态工作点的两种切换方向可以独立核对。目标不同的工况另算。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| gfl_to_gfm_mapped 同一工作点的 PWM 请求跳步 | 双向切换的无冲击工况 | 0 | 0 | V | 0.2 | 原文方程或参数 |
| gfm_to_gfl_mapped 同一工作点的 PWM 请求跳步 | 双向切换的无冲击工况 | 0 | 0 | V | 0.2 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 不同目标下的动态过程仍受采样和装置电流限幅影响。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
