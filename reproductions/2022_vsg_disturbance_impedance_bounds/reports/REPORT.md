# Analysis and Improvement of Large-Disturbance Stability for Grid-Connected VSG Based on Output Impedance Optimization

[Paper DOI](https://doi.org/10.1109/TPEL.2022.3153563)

原 VSG 和故障恢复线路，分起始角及 PCC 残压求峰值和稳定边界。

保留近标称门槛与原表工况对照，实际相位变化作为敏感性。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Z=2.51 Ω 电流峰 | Fig. 11 电流峰 | 51 | 50.877882 | A | 1.2 | 原文起始角 |
| Z=2.1 Ω 电流峰 | Fig. 11 电流峰 | 60 | 60.811183 | A | 1.2 | 原文起始角 |
| 暂态阻抗边界 | Figs. 13–14 | 5.05 | 5.0218887 | Ω | 0.05 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原实验准确残压、起始相位和切换凹点未提供。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
