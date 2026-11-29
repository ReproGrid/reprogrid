# Data-Light Oscillation Mode Identification for Fast Stability Assessment of Grid-Tied Converters

[Paper DOI](https://doi.org/10.1109/TPEL.2025.3556387)

原 20 kHz 生成的多模态合成信号，同 80 ms 特征数据。

此范围的 6 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 模态1 频率 | 80 ms 期刊辨识工况 | 50 | 49.999996 | Hz | 0.03 | 原信号 |
| 模态2 频率 | 80 ms 期刊辨识工况 | 500 | 500.00087 | Hz | 0.03 | 原信号 |
| 模态3 频率 | 80 ms 期刊辨识工况 | 1000 | 999.99885 | Hz | 0.03 | 原信号 |
| 模态1 衰减率 | 80 ms 期刊辨识工况 | 0 | -2.1474399e-07 | s⁻¹ | 0.01 | 原信号 |
| 模态2 衰减率 | 80 ms 期刊辨识工况 | -4 | -3.9978648 | s⁻¹ | 0.01 | 原信号 |
| 模态3 衰减率 | 80 ms 期刊辨识工况 | 6 | 5.9928073 | s⁻¹ | 0.01 | 原信号 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原实时数据采集和逆变器模型文件未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
