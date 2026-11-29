# Analysis and Enhancement of Static and Dynamic Power Transfer Limits of Grid-Forming Energy Storage Converter Under Ultra-Weak Grids

[Paper DOI](https://doi.org/10.1109/TPEL.2026.3665555)

原超弱网 ESC 的功率圆和电流电压边界，保留原 SCR/RX。

Fig. 3 标注得到独立求根支持，补偿扇区稳定另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 放电极限 | Fig. 3，R/X=1 的标记 | 0.86 | 0.86142989 | pu | 0.01 | 原文方程或参数 |
| 充电极限 | Fig. 3，R/X=1 的标记 | -0.51 | -0.5078765 | pu | 0.01 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实际前馈处理、调制饱和及峰值电流口径仍有解释空间。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
