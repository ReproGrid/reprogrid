# Carrier-Based Generalized Discontinuous PWM Strategy for Single-Phase Three-Legs Active Power Decoupling Converters

[Paper](https://doi.org/10.1109/tie.2020.3038099)

Independent numerical study of A pole voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三桥臂有源功率解耦的电流选相 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| ac_capacitance_uF | Eq. (9), Section III | 130 | 131.53301 | 2 | published model, equation, switching state or table-derived check |
| preserved_line_voltage | Eqs. (7)–(8) | 0 | 5.6843419e-14 | 1e-10 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the published three-leg Fig. 1 topology, including the separate AC capacitor and inductor. Use a stiff 400 V DC boundary to isolate the choice of PWM zero sequence.
- Run one carrier at each declared electrical angle with grid current and capacitor excitation computed from the source operating conditions. The full PFC and APD regulators and the event at 0.2 seconds are outside the held-reference bench.
- Eligibility requires an extreme pole command. Apply Fig. 2's maximum-current eligible phase and compare with min–max SVPWM and voltage-only DPWM1. The native leg-edge current sum is a relative proxy; device switching-energy or efficiency curves require the unreported implementation details.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 24 saved arrays (24024 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

电流指标是开关损耗的单载波代理量。直流母线施加刚性边界，PFC/APD 闭环、0.2 s 切入以及器件损耗模型待补。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for apd current gdpwm. A pole voltage (V) against Time (µs).](../figures/model_response.png)

三桥臂有源功率解耦的电流选相 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
