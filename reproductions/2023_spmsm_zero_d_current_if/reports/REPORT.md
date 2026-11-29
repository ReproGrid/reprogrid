# I-F Control With Zero $D$-Axis Current Operation for Surface-Mounted Permanent Magnet Synchronous Machine Drives

[Paper DOI](https://doi.org/10.1109/TPEL.2023.3246361)

原 I/f 同步旋转 PMSM 与 5.8 Nm 负载；低速与高速同时复算。

本次只验证原主张的稳态零 d 电流。峰值及限幅敏感性可查。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 450 rpm 加载后的 d 轴电流中位 | Fig. 14 / 零 d 轴运行 | 0 | 1.3613655e-05 | A | 0.05 | 缺参基准 |
| 4500 rpm 加载后的 d 轴电流中位 | Fig. 14 / 零 d 轴运行 | 0 | 1.3233143e-06 | A | 0.05 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原转动阻尼、角偏和台架 ADC 动态未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
