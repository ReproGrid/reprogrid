# Control Design of a Single-Phase Inverter Operating With Multiple Modulation Strategies and Variable Switching Frequency

[Paper](https://doi.org/10.1109/tpel.2020.3008573)

Independent numerical study of Storage capacitor voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖单相飞跨电容逆变器的四个状态。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| input_rail | Fig. 1 and slope definitions in Figs. 3–5 | [400, 2.5] | [400, 2.5] | 0.025 | published model, equation, switching state or table-derived check |
| storage_positive | Fig. 1 and slope definitions in Figs. 3–5 | [340, 1.75] | [340, 1.75] | 0.025 | published model, equation, switching state or table-derived check |
| storage_complement | Fig. 1 and slope definitions in Figs. 3–5 | [60, -1.75] | [60, -1.75] | 0.025 | published model, equation, switching state or table-derived check |
| zero_rail | Fig. 1 and slope definitions in Figs. 3–5 | [0, -2.5] | [-1.8897284e-13, -2.5] | 0.025 | published model, equation, switching state or table-derived check |
| capacitor_envelope_V | Fig. 2(b), digitized approximately | [293, 380] | [293.47378, 380.88468] | 8 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The two-level q leg is clamped low in the selected positive-side interval. The four native switch-state probes characterize the plant slopes for the paper's inversion. The positive 200 V AC port and 3 A initial current are declared local test conditions.
- The cycle envelope is calculated from 1 kW and 340 V initial energy midpoint from Fig. 2. It tests the buffer-energy mechanism; the complete nineteen-mode optimizer and experimental GaN switching-loss curves are not assumed.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 5 saved arrays (2005 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

200 V 是局部测试瞬间的明确边界。十九种模式的闭环调度及 GaN 损耗尚未覆盖。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for single vsf control. Storage capacitor voltage (V) against Time (ms).](../figures/model_response.png)

单相飞跨电容逆变器的四个状态的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
