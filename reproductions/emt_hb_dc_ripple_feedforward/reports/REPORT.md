# Comprehensive Spectral Analysis of PWM Waveforms With Compensated DC-Link Oscillations

[Paper](https://doi.org/10.1109/tpel.2020.2996418)

Independent numerical study of Inductor voltage average (pu), Inductor current average (pu). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖半桥母线纹波前馈补偿。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| feedforward_2f_3f_VL | Eqs. (4)–(5) | [0, 0] | [0, 0] | 1e-12 | published model, equation, switching state or table-derived check |
| flat_fundamental | Eq. (3), Fig. 5(a) | 0.1 | 0.1 | 1e-12 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Build the Fig. 5 half bridge, opposing 0.5 pu ideal source and 0.1 pu inductor. Base voltage and current 100 V and 10 A are declared for the per-unit model.
- Use the ideal fundamental PR voltage demand corresponding to 1 pu current and source X=0.1 pu. Controller gains are not specified. This isolates feedforward Eq. (4) from closed-loop gain choices.
- The paper's Fig. 7 separately prints modulation depth 0.9. The carrier frequency for these benches is 5 kHz with 2.5 and 10 kHz sensitivity because Fig. 5 does not label its carrier.
- Directly compare low-frequency voltage coefficients. Uncompensated DC inductor voltage can produce a current ramp when ideal series R is zero. Report raw traces and voltage-derived harmonics.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 7 saved arrays (21007 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

复现式 (4) 的母线电压归一化，采用对应 1 pu 电流的固有基频电压指令、声明的载波频率和 Fig. 7 单独给出的 0.9 调制度。PR 增益未知。 另一路工作台记录中，模型间比较有 0 项超差，步长比较有 2 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 0 model-reference and 2 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Numerical model output for hb dc ripple feedforward. Inductor voltage average (pu); Inductor current average (pu) against Time (ms).](../figures/model_response.png)

半桥母线纹波前馈补偿的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
