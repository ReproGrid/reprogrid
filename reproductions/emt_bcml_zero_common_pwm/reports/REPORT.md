# Space Vector Pulsewidth Modulation Based on a Novel Digital Coordinate Transformation for Multilevel Inverters Eliminating Common-Mode Voltages

[Paper](https://doi.org/10.1109/tie.2024.3357843)

Independent numerical study of Pole voltage (V), Current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖15 电平二进制 CHB 零共模调制。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| zcmv_count | Eq. (6), N=15 | 169 | 169 | 0 | published model, equation, switching state or table-derived check |
| delta_plus_v1 | Fig. 7(a) | [6, -6, 0] | [6, -6, 0] | 0 | published model, equation, switching state or table-derived check |
| delta_minus_v1 | Fig. 7(b) | [7, -6, -1] | [7, -6, -1] | 0 | published model, equation, switching state or table-derived check |
| nominal_zcmv | Eqs. (7), (12); Fig. 7(a,b) | 0 | 0 | 1e-08 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The experiment is a 15-level binary-weighted cascaded bridge; keep the 1:2:4 cells and star RL load.
- Two fixed sector-1 switching intervals use the published V1 and order. The unprinted dwell fractions are declared test inputs, not estimates from the experiment.
- Cell sources are stiff at the specified voltage. Increase A-phase 4Vdc cell voltage by 0.2% and 1% to assess residual common mode.
- The high-frequency switching pulse uses ideal reciprocal cells. Higher-cell deadtime spikes and the full modulation-index sweep are not inferred.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (8002 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

测试覆盖两种固定参考矢量。载波分配的驻留比例是另列测试输入，未从原图反推。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for bcml zero common pwm. Pole voltage (V); Current (A) against Time (ms).](../figures/model_response.png)

15 电平二进制 CHB 零共模调制的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
