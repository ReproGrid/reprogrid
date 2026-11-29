# High-Fidelity Model Order Reduction for Microgrids Stability Assessment

[Paper DOI](https://doi.org/10.1109/TPWRS.2017.2707400)

原 GFM、同原线路，比对全阶、高保真、常规降阶。

三种模型按各状态方程的最右特征值直接分类。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 全阶 暂态分类稳定 | Fig. 6 三阶模型比较 | False | False |  | – | 缺参基准 |
| 高保真 暂态分类稳定 | Fig. 6 三阶模型比较 | False | False |  | – | 缺参基准 |
| 传统 暂态分类稳定 | Fig. 6 三阶模型比较 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 归算调节基准、原反应延迟和功率工况说明不足。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
