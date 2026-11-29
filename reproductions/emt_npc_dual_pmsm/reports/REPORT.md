# Interleaved Model Predictive Control for Three-Level Neutral-Point-Clamped Dual Three-Phase PMSM Drives With Low Switching Frequencies

[Paper](https://doi.org/10.1109/tpel.2021.3068562)

Independent numerical study of d-axis pulse response (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖双三相 PMSM 的互感电流预测。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| d_one | Table I and continuous dual-winding submodel in Sec. II | [0.44444444, -0.22222222] | [0.44388941, -0.22177826] | 0.008 | published model, equation, switching state or table-derived check |
| d_both | Table I and continuous dual-winding submodel in Sec. II | [0.22222222, 0.22222222] | [0.22211115, 0.22211115] | 0.008 | published model, equation, switching state or table-derived check |
| q_one | Table I and continuous dual-winding submodel in Sec. II | [0.41269841, -0.25396825] | [0.41217057, -0.25349709] | 0.008 | published model, equation, switching state or table-derived check |
| q_both | Table I and continuous dual-winding submodel in Sec. II | [0.15873016, 0.15873016] | [0.15867348, 0.15867348] | 0.008 | published model, equation, switching state or table-derived check |
| time_us | Fig. 17 and Sec. V-B | [133, 67] | [133.33333, 66.666667] | 0.5 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- At standstill and fixed rotor angle, the self/mutual dq subsystem is an exact two-winding RL network. The mutual term follows Lself-Lleak. The two 50 V d/q boundary states are declared hardware tests of this physical predictor; they do not reuse an unreported experimental PWM waveform.
- The reported vector-selection timing is independently checked. Motor rotation, saturation, torque control and current THD need the six-phase rotating plant and controller and are outside this benchmark.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (804 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

互感由表中自感减漏感构成，是公共磁化假设，已扫互感 ±20%。未作完整旋转转矩、MPC 调度或 THD 波形回放。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for npc dual pmsm. d-axis pulse response (A) against Time (ms).](../figures/model_response.png)

双三相 PMSM 的互感电流预测的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
