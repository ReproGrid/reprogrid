# Fixed Switching Period Discrete-Time Sliding Mode Current Control of a PMSM

[Paper DOI](https://doi.org/10.1109/TIE.2017.2745469)

按原文 PMSM、三线星接桥、175 V 母线半压，求固定带宽周期并对可变带宽做采样重跑。

解析周期端点与正文一致，预测带宽时均值约 79.94 μs。实物的瞬态电流不能仅由周期吻合判成复现。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 定带宽理论最短开关周期 | Fig. 9 / Eq. (25) | 75 | 75.294118 | μs | 0.5 | 原文参数 |
| 定带宽理论最长开关周期 | Fig. 9 / Eq. (25) | 118 | 117.64706 | μs | 0.5 | 原文参数 |
| 定带宽实测最短周期与模型值 | Fig. 9 | 72 | 75.294118 | μs | 5 | 原文分析条件 |
| 定带宽实测最长周期与模型值 | Fig. 9 | 120 | 117.64706 | μs | 5 | 原文分析条件 |
| 可变带宽的开关周期目标 | Fig. 10 | 80 | 79.944412 | μs | 5 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- DSP 的实际等效控制扰动估算、死区与限幅策略缺失。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
