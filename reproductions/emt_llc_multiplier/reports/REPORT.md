# An Ultrawide Range Pulse Width Modulated LLC Converter With Voltage Multiplier Rectifiers

[Paper](https://doi.org/10.1109/tpel.2024.3519387)

Independent numerical study of Ideal endpoint output (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖超宽输出 LLC 倍压整流。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| series_resonance_kHz | Eq. (2), Table II | 300 | 300.77457 | 1.5 | published model, equation, switching state or table-derived check |
| full_bridge_normalized_gain | Eq. (1), Fig. 8 and Table II | 1 | 1 | 0.12 | published model, equation, switching state or table-derived check |
| doubler_normalized_gain | Eq. (1), Fig. 8 and Table II | 2 | 2 | 0.18 | published model, equation, switching state or table-derived check |
| quadrupler_normalized_gain | Eq. (1), Fig. 8 and Table II | 4 | 4 | 0.3 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The two 5.6 nF elements in Table II give 11.2 nF, as corroborated by Eq. (2) and the resonance frequency.
- Steady gain endpoints are exercised with fixed auxiliary switch states. The ideal reference sets the load using its stated 1 kW and Eq. (1). Inductor currents initially zero, output precharge from the independently derived gain limits. The operating point is verified by a late-window average.
- Auxiliary and diode capacitive transitions and the unspecified voltage-loop initial state are outside the endpoint model. Forward voltage is a declared sensitivity.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (1203 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

结果覆盖稳态增益端点和正向压降敏感性。器件电容、连续 PWM 过渡和 ZVS 的实验指标待进一步模型。带事件切步的 CDA 在倍压工况出现二极管状态循环，固定网格梯形和减半步长均可运行。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for llc multiplier. Ideal endpoint output (V) against Time (ms).](../figures/model_response.png)

超宽输出 LLC 倍压整流的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
