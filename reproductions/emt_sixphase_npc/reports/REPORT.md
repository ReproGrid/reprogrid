# A Space Vector PWM Technique for a Three-Level Symmetrical Six-Phase Drive

[Paper](https://doi.org/10.1109/tie.2017.2703668)

Independent numerical study of Phase A voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三电平六相 NPC 的 SVPWM 状态枚举。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| state_and_sequence_counts | Sec. II-B/C and Fig. 2 | [729, 665, 189, 157, 28, 7, 64, 32] | [729, 665, 189, 157, 28, 7, 64, 32] | 0 | published model, equation, switching state or table-derived check |
| published_fundamental_peak | Eq. (8) and Figs. 8–9 | [40, 100] | [39.954341, 99.89961] | 0.8 | published model, equation, switching state or table-derived check |
| voltage_second_plane_balance | Eqs. (1)–(6), Table I | 0 | 1.2789769e-13 | 1e-08 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Apply the printed S1 switching sequences and the published mirror/rotation mapping. Determine the sub-sector using geometric boundaries before dwell solution.
- The voltage-only native harness uses the two fixed DC halves and the six stator series R-L branches with one floating neutral. Rotor dynamics and 6 μs hardware dead time are contextual and are absent from the ideal voltage-vector checks.
- Hold the ideal reference inside each carrier interval, sampled at its midpoint. Additional selected-angle native probes are declared algorithm evaluations.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (2240 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

工作台核验所选 22 个角度的相电压平均值。完整感应机转子动态和实测 6 µs 死区不在这组电压矢量试验内。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for sixphase npc. Phase A voltage (V) against Time (ms).](../figures/model_response.png)

三电平六相 NPC 的 SVPWM 状态枚举的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
