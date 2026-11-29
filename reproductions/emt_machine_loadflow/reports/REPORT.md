# Multiphase Load-Flow Solution and Initialization of Induction Machines

[Paper](https://doi.org/10.1109/tpwrs.2017.2721547)

Independent numerical study of Stator currents (A), Instantaneous power (kW). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖感应电机不平衡 EMT 初始化。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| slip | Case 1 results, PDF p.4 | 0.00727434 | 0.0072818485 | 3.5e-05 | reported output or trend at the listed conditions |
| positive_negative_current_A | Table II, PDF p.5 | [1416.2, 80.4] | [1416.9904, 78.651613] | 3.5 | reported output or trend at the listed conditions |
| Q_kvar | Case 1 and Table III operating point, PDF p.5 | 490 | 490.01254 | 5 | reported output or trend at the listed conditions |
| EMT_mean_P_kW | Case 3 and Fig. 7, PDF p.6–7 | 1000 | 999.98144 | 4 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the published Case 1 rounded BUS2LV RMS phasors of Table III as the terminal boundary. The local machine is the case-I 1200 kVA single cage. No zero-sequence path.
- Table I omits a finite core loss branch and cage factors. Use open core-loss resistance and zero cage modifiers for this steady-speed time window. Scan phasor rounding and stator/rotor resistance separately.
- Rotor speed is fixed at solved load-flow value for the steady initialization test. Mechanical inertia, network power-flow solve and large distribution network are outside this local EMT benchmark.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (5001 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

固定机械转速用于初始化试验。完整馈线、转动惯量与转矩闭环待单独建模。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for machine loadflow. Stator currents (A); Instantaneous power (kW) against Time (ms).](../figures/model_response.png)

感应电机不平衡 EMT 初始化的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
