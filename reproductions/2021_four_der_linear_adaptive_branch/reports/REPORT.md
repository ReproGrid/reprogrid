# Nonlinear Multiple Models Adaptive Secondary Voltage Control of Microgrids

[Paper DOI](https://doi.org/10.1109/TSG.2020.3023307)

原文四 DER 和二次启用时序，带 CPL 的物理节点与在线自适应支路联算。

四节点 300 V 器件的末段恢复可复算，原负荷切换的极值待原读数核验。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| DG1 二次恢复末段平均电压 | 原文四节点恢复波形 | 300 | 299.84382 | V | 0.5 | 缺参基准 |
| DG2 二次恢复末段平均电压 | 原文四节点恢复波形 | 300 | 300.22458 | V | 0.5 | 缺参基准 |
| DG3 二次恢复末段平均电压 | 原文四节点恢复波形 | 300 | 299.97043 | V | 0.5 | 缺参基准 |
| DG4 二次恢复末段平均电压 | 原文四节点恢复波形 | 300 | 299.93296 | V | 0.5 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原文滤波系数、运行绝对时间戳和负荷时滞缺失。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
