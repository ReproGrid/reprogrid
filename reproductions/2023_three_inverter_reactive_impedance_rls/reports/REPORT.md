# Accurate Reactive Power Sharing Strategy for Droop-Based Islanded AC Microgrids

[Paper DOI](https://doi.org/10.1109/TIE.2022.3167141)

原三并联逆变器各支路和电压采样，用公开遗忘因子辨识原阻抗。

原线参数与无噪声辨识结果逐项对照；通讯丢失以后单独分析。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 线路 1 辨识电阻 | 原三线路 / RLS | 1 | 1.0039479 | Ω | 0.02 | 原电路、无噪声 |
| 线路 2 辨识电阻 | 原三线路 / RLS | 0.5 | 0.50197396 | Ω | 0.02 | 原电路、无噪声 |
| 线路 3 辨识电阻 | 原三线路 / RLS | 0.75 | 0.75296094 | Ω | 0.02 | 原电路、无噪声 |
| 线路 1 辨识电感 | 原三线路 / RLS | 1.6 | 1.6000658 | mH | 0.02 | 原电路、无噪声 |
| 线路 2 辨识电感 | 原三线路 / RLS | 0.8 | 0.8000329 | mH | 0.02 | 原电路、无噪声 |
| 线路 3 辨识电感 | 原三线路 / RLS | 1.2 | 1.2000493 | mH | 0.02 | 原电路、无噪声 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原现场的幅频噪声和硬件时间对齐未知。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
