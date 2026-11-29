# DC-Link Voltage-Balancing Strategy Based on Optimal Switching Sequence Model Predictive Control for Single-Phase H-NPC Converters

[Paper](https://doi.org/10.1109/tie.2019.2941131)

Independent numerical study of Vector voltage (V), Capacitor voltage difference slope (V/s). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖单相 H-NPC 九矢量和中点电荷。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| output_voltage_vectors_V | Table I, PDF p.4 | [0, 200, 400, -200, 0, 200, -400, -200, 0] | [0, 200, 400, -200, 0, 200, -400, -200, 0] | 1e-10 | published model, equation, switching state or table-derived check |
| normalized_midpoint_current | Table I and Eq. (4), PDF p.3–4 | [0, 1, 0, -1, 0, -1, 0, 1, 0] | [0, 1, 0, -1, 0, -1, 0, 1, 0] | 1e-10 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the two three-level legs, split capacitors and nominal R and L of Table VII. The switching-vector fixture injects the paper's 10 A limit into the inverter port (both polarities) and holds each vector for one sampling period.
- The grid source is replaced by the current fixture only for the capacitance-slope test. The voltage level and charge direction under each of the nine OSS-MPC basis vectors can then be checked independently.
- Table VII lists 2.01 mΩ and 0.013 p.u. for r. Log the alternative interpretation using 230 V and 3.5 kVA as bases and scan its effect on the one-step current calculation. QP sequence selection and the closed-loop balancing transient are not inferred from the vector fixture.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (9 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

原生工程覆盖固定矢量物理支路和预测模型输入。在线最优序列求解和 Fig. 7 闭环，需要补上原文调制控制器。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Nine switching states mapped to terminal voltage and normalized midpoint current.](../figures/model_response.png)

九个开关状态的端口电压与归一化中点电流分布。
