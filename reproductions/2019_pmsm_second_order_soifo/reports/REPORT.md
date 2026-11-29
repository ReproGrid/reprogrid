# Improved Nonlinear Flux Observer-Based Second-Order SOIFO for PMSM Sensorless Control

[Paper DOI](https://doi.org/10.1109/TPEL.2018.2822769)

原二阶 SOIFO 对各低通和积分表达式，逐点读取图 5 幅相并以原增益定义比较。

原图增益口径的频响误差直接记录，未归一化的 ~50 dB 差也保留。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| integrator 频响计算相对图的 RMS 偏差 | Fig. 5 矢量频响 | 0 | 0.0032566562 | dB | 0.15 | 原图纵轴与公式增益 |
| lpf 频响计算相对图的 RMS 偏差 | Fig. 5 矢量频响 | 0 | 0.0042326455 | dB | 0.15 | 原图纵轴与公式增益 |
| soifo 频响计算相对图的 RMS 偏差 | Fig. 5 矢量频响 | 0 | 0.0038099127 | dB | 0.15 | 原图纵轴与公式增益 |
| second_order 频响计算相对图的 RMS 偏差 | Fig. 5 矢量频响 | 0 | 0.0046069221 | dB | 0.15 | 原图纵轴与公式增益 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 固定速度源输入与实际运行位置误差的台架数据未发布。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
