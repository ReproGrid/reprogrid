# Isochronous Architecture-Based Voltage-Active Power Droop for Multi-Inverter Systems

[Paper DOI](https://doi.org/10.1109/TSG.2020.3037159)

原两机下垂电压、相位补偿和对称 0.2 Ω 支路，重算公开功率因数工况。

此范围的 4 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 同额定支路测试 1 的有功分担比 | Figs. 7–8 / 两并机 0.58 kVA | 1 | 1 |  | 0.03 | 原文方程或参数 |
| 同额定支路测试 1 的无功分担比 | Figs. 7–8 / 两并机 0.58 kVA | 1 | 1 |  | 0.03 | 原文方程或参数 |
| 同额定支路测试 2 的有功分担比 | Figs. 7–8 / 两并机 0.58 kVA | 1 | 1 |  | 0.03 | 原文方程或参数 |
| 同额定支路测试 2 的无功分担比 | Figs. 7–8 / 两并机 0.58 kVA | 1 | 1 |  | 0.03 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原相位参考同步、测量延迟与硬件线路偏差留作单独扰动。比较以同额定分担为准。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
