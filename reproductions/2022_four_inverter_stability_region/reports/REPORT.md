# Identification of Stability Regions in Inverter-Based Microgrids

[Paper DOI](https://doi.org/10.1109/TPWRS.2021.3121629)

原四变流器耦合网络和模态分解，独立从描述矩阵及多项式求根。

独立网络模型的临界特征值和三个非零模态逐项落在预设容差内。公开包保留网络模态、随机负荷扫描和下垂参数扫描。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 临界广义特征值 μ | Fig. 2 / Table I | 0.826 | 0.82569145 |  | 0.001 | 原文方程或参数 |
| 四节点 μ1 | Fig. 2 / Table I | 0.01 | 0.0097745525 |  | 0.008 | 原文方程或参数 |
| 四节点 μ2 | Fig. 2 / Table I | 0.34 | 0.33840597 |  | 0.008 | 原文方程或参数 |
| 四节点 μ3 | Fig. 2 / Table I | 0.67 | 0.67181948 |  | 0.008 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 加载后的耦合不完全满足原无负载证明假设。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
