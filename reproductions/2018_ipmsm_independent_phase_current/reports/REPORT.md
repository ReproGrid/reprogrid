# Independent Phase Current Reconstruction Strategy for IPMSM Sensorless Control Without Using Null Switching States

[Paper DOI](https://doi.org/10.1109/TIE.2017.2767542)

原文星接 IPMSM、两电平桥、8 kHz PWM。独立枚举矢量驻留时间与换相，从每扇区的相电流样点恢复电流。

四种序列的换相数均与原文一致。可用电压半径减少 8%，高调制度工况需计入。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 每周期的桥臂换相数 a | Fig. 6(a) | 6 | 6 | 次 | 0 | 原文参数 |
| 每周期的桥臂换相数 b | Fig. 6(b) | 6 | 6 | 次 | 0 | 原文参数 |
| 每周期的桥臂换相数 c | Fig. 6(c) | 6 | 6 | 次 | 0 | 原文参数 |
| 每周期的桥臂换相数 d | Fig. 6(d) | 4 | 4 | 次 | 0 | 原文参数 |
| 内切电压域缩减 | Fig. 5(b) / Eq. (5) | 8 | 8 | % | 0.01 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 图 9–15 为实验波形。台架有效采样延时、死区、注入相位和控制器原始数据未取得。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
