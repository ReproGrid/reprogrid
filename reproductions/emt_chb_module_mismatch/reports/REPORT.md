# A Coordinated Compensation Strategy for Module Mismatch of CHB-PV Systems Based on Improved LS-PWM and Reactive Power Injection

[Paper](https://doi.org/10.1109/tie.2018.2842789)

Independent numerical study of Cell average voltages (V), Phase current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖四单元 CHB 的光伏功率不匹配。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| Fig5_active_shares | Fig. 5, increasing cell-voltage order | [0.045, 0.249, 0.336, 0.371] | [0.044651422, 0.24877523, 0.33556324, 0.37101011] | 0.008 | reported output or trend at the listed conditions |
| TableII_normalized_sources | Table II | [0.25, 0.25, 0.25, 0.25, 0.0625, 0.3125, 0.3125, 0.3125, 0.0667, 0.2667, 0.3333, 0.3333, 0.0833, 0.0833, 0.4167, 0.4167, 0.0909, 0.0909, 0.3636, 0.4545, 0.125, 0.125, 0.125, 0.625] | [0.25, 0.25, 0.25, 0.25, 0.0625, 0.3125, 0.3125, 0.3125, 0.066666667, 0.26666667, 0.33333333, 0.33333333, 0.083333333, 0.083333333, 0.41666667, 0.41666667, 0.090909091, 0.090909091, 0.36363636, 0.45454545, 0.125, 0.125, 0.125, 0.625] | 0.00012 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the four published 87 V H-bridge cells and 5 mH series filter at 60 Hz. Fig. 5 assumes fixed dc links, near-unity power factor and mostly neglects the filter reactive generation for reference slicing; the native power allocation bench forces the declared sinusoidal current.
- The actual DSP balancing/boost loops are not in this steady allocation benchmark. An initialization leakage of 100 MΩ across the ideal AC current source provides a finite electrical reference for the series inductor.
- Native sensitivity changes all four dc link voltages equally by ±5%. This is a tolerance probe, not a replacement for the 87 V nominal input.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (20001 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

工频边界采用声明的正弦电流。初始参考电阻只作数值条件。实际 PV、DSP 补偿和均压闭环需额外控制数据。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for chb module mismatch. Cell average voltages (V); Phase current (A) against Time (ms).](../figures/model_response.png)

四单元 CHB 的光伏功率不匹配的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
