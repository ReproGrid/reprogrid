# Placing Grid-Forming Converters to Enhance Small Signal Stability of PLL-Integrated Power Systems

[Paper DOI](https://doi.org/10.1109/TPWRS.2020.3042741)

保留原文四变流器结点及 Kron 缩减，枚举 AB 两台 GFM 的全部位置。

六个组合的表值及最优位置获得定量支持，额定值不等的变体单列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 放置 GFM [1, 2] 的 gSCR | Tables IV–V | 3.1504 | 3.1503884 |  | 6e-05 | 原文参数 |
| 放置 GFM [1, 3] 的 gSCR | Tables IV–V | 4.927 | 4.9270369 |  | 6e-05 | 原文参数 |
| 放置 GFM [1, 4] 的 gSCR | Tables IV–V | 4.0239 | 4.0239478 |  | 6e-05 | 原文参数 |
| 放置 GFM [2, 3] 的 gSCR | Tables IV–V | 4.9437 | 4.9437019 |  | 6e-05 | 原文参数 |
| 放置 GFM [2, 4] 的 gSCR | Tables IV–V | 4.0338 | 4.0338463 |  | 6e-05 | 原文参数 |
| 放置 GFM [3, 4] 的 gSCR | Tables IV–V | 5.7711 | 5.7711137 |  | 6e-05 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 有限带宽 GFM 作为另一物理模型。台架原控制源文件未得到。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
