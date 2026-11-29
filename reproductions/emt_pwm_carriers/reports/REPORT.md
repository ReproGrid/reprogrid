# Generalized Multicarrier PWM Technique for Two-Level Voltage Source Inverters

[Paper](https://doi.org/10.1109/tie.2022.3190872)

Independent numerical study of Common-mode voltage (V), Bridge DC current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三相独立载波 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| min_CMV_angles_deg | Fig. 4 description, Eq. (4)–(7), PDF p.3–4 | [120, 240] | [120, 240] | 3 | reported output or trend at the listed conditions |
| min_PCC_current_THD_angles_deg | Fig. 6 and corresponding text, PDF p.6–7 | [0, 0] | [0, 0] | 4 | reported output or trend at the listed conditions |
| equation_4_vs_cmv_switching_harmonics | Eqs. (4)–(6), PDF p.3–4 | [6.9702918e-20, 2.1774914e-19, 5.8756995e-18, 2.1903857e-33, 0.1356335, 0, 5.2852535e-17, 4.2568169e-17, 2.4399031e-17, 1.7719283e-33, 0.0061402097, 1.7332428e-34, 9.3457884e-21, 7.0473129e-34, 1.8938174e-17, 4.3780135e-18, 8.561418e-17, 0, 0.12545283, 2.4417123e-33, 1.6917684e-17, 3.7467482e-17, 8.4588421e-18, 3.3598983e-33, 0.010953722, 6.5233369e-34, 0.014124147, 4.5428571e-33, 4.7005596e-17, 0, 5.9187722e-17, 2.3099301e-33, 0.07769218, 2.1903857e-33, 7.5658184e-18, 3.3828028e-17, 2.7278946e-17, 1.4451469e-32, 0.014124147] | [0.00012961731, 2.8501573e-05, 0.00020801917, 5.3190334e-05, 0.1356388, 1.4316203e-05, 0.0002636589, 7.2056462e-05, 0.00030545488, 0.0003175583, 0.0060202215, 7.9477561e-06, 6.7610347e-05, 9.4163122e-06, 0.00015134424, 3.8794295e-05, 0.0002377482, 0.00024806188, 0.12543723, 0.00013085866, 0.00022904527, 5.2269191e-05, 0.00026062137, 0.00041718376, 0.010916001, 0.00010659251, 0.014194834, 7.724283e-05, 5.0701855e-05, 0.00023484299, 0.00017868926, 0.00015879108, 0.077722111, 0.00036657828, 0.0002378858, 9.2555951e-06, 0.00029091436, 0.00017690775, 0.014159497] | 0.012 | published model, equation, switching state or table-derived check |
| source_average_dc_current | Eq. (18), PDF p.6 | 4.1548707 | 4.1541985 | 0.09 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Three independent triangular carriers and bipolar leg gates as in Fig. 2. Use the published 700 V and modulation and L. The voltage rotating frequency is assumed 50 Hz for the small bench.
- CMV and THD compare the paper’s m<=3, n<=6 subband under the common normalization. The small time-domain harness uses imposed phase currents for DC high-frequency ripple and a separate ideal line inductance for current harmonic impact.
- The capacitor lifetime model, layout and parasitic leakage-current path are outside the passive VSC model. The two optimum-angle figures are read from the text.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (240000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

实际电容 ESR 频谱、漏电路径和寿命没有实测输入。电流基波采用原文功率因数。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for pwm carriers. Common-mode voltage (V); Bridge DC current (A) against Time (ms).](../figures/model_response.png)

三相独立载波 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
