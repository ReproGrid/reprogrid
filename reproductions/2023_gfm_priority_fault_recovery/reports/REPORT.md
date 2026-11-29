# Fault Recovery Analysis of Grid-Forming Inverters With Priority-Based Current Limiters

[Paper DOI](https://doi.org/10.1109/TPWRS.2022.3221209)

原 GFM 优先限流和状态机，原图像素读回后逐位置与时间积分比较。

栅格分类和区间宽度都有独立定量表。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| SCR=1.3 φ=0 状态 | Fig. 4 原栅格采点 | empty | empty |  | – | 原文方程或参数 |
| SCR=3.54 φ=0 状态 | Fig. 4 原栅格采点 | normal | normal |  | – | 原文方程或参数 |
| SCR=6.8 φ=0 状态 | Fig. 4 原栅格采点 | oscillation | oscillation |  | – | 原文方程或参数 |
| SCR=1.61 φ=-1.4 状态 | Fig. 4 原栅格采点 | oscillation | oscillation |  | – | 原文方程或参数 |
| SCR=3 φ=-0.5 状态 | Fig. 4 原栅格采点 | oscillation | oscillation |  | – | 原文方程或参数 |
| SCR=5 φ=-1 状态 | Fig. 4 原栅格采点 | oscillation | oscillation |  | – | 原文方程或参数 |
| SCR=1.3 φ=0 振荡区宽度 | Fig. 4 原栅格长度 | 0 | 0 | rad | 0.025 | 原文方程或参数 |
| SCR=3.54 φ=0 振荡区宽度 | Fig. 4 原栅格长度 | 0 | 0 | rad | 0.025 | 原文方程或参数 |
| SCR=6.8 φ=0 振荡区宽度 | Fig. 4 原栅格长度 | 0.030353982 | 0.012413347 | rad | 0.025 | 原文方程或参数 |
| SCR=1.61 φ=-1.4 振荡区宽度 | Fig. 4 原栅格长度 | 1.7767257 | 1.7861172 | rad | 0.025 | 原文方程或参数 |
| SCR=3 φ=-0.5 振荡区宽度 | Fig. 4 原栅格长度 | 0.56362832 | 0.55592846 | rad | 0.025 | 原文方程或参数 |
| SCR=5 φ=-1 振荡区宽度 | Fig. 4 原栅格长度 | 1.3452212 | 1.3633833 | rad | 0.025 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原电流反馈测点、采样门槛、故障动作原始轨迹不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
