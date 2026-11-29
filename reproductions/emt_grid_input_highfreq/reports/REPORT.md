# Accurate High-Frequency Modeling of the Input Admittance of PWM Grid-Connected VSCs

[Paper](https://doi.org/10.1109/tpel.2022.3171611)

Independent numerical study of Input admittance (dBS), Admittance phase (deg). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖VSC 多频输入导纳。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| dc_modulator_exp_vs_cos | Eqs. (5)–(6), PDF p.4 | [1, 1, 1, 1, 1, 1, 1, 1, 0.96759909, 0.88192126, 0.7208536, 0.48862124, 0.19509032, 0.13701234, 0.77301045, 0.99518473, 0.93682491, 0.77301045, 0.47830872, 0.086286366, 0.34611706, 0.73165121, 0.95694034, 0.43640924] | [1, 1, 1, 1, 1, 1, 1, 1, 0.96759909, 0.88192126, 0.7208536, 0.48862124, 0.19509032, 0.13701234, 0.77301045, 0.99518473, 0.93682491, 0.77301045, 0.47830872, 0.086286366, 0.34611706, 0.73165121, 0.95694034, 0.43640924] | 1e-12 | published model, equation, switching state or table-derived check |
| sac_Bessel_vs_fundamental_quadrature | Eqs. (16)–(17), PDF p.7 | [0.99739551, 0.99038491, 0.97668145, 0.95553464, 0.9258514, 0.88663875, 0.77317513, 0.66244061, 0.98960237, 0.96181686, 0.90835495, 0.82805523, 0.7198304, 0.58485733, 0.24498359, 0.01542899, 0.97668145, 0.91511855, 0.79978148, 0.63443762, 0.42717315, 0.19520693, 0.24093181, 0.39617591, 0.95873362, 0.85163191, 0.65848492, 0.40002976, 0.11085443, 0.15693406, 0.40094728, 0.219277, 0.93589883, 0.77317513, 0.49417053, 0.15493693, 0.16366992, 0.36719293, 0.20698284, 0.17390424] | [0.99739551, 0.99038491, 0.97668145, 0.95553464, 0.9258514, 0.88663875, 0.77317513, 0.66244061, 0.98960237, 0.96181686, 0.90835495, 0.82805523, 0.7198304, 0.58485733, 0.24498359, 0.01542899, 0.97668145, 0.91511855, 0.79978148, 0.63443762, 0.42717315, 0.19520693, 0.24093181, 0.39617591, 0.95873362, 0.85163191, 0.65848492, 0.40002976, 0.11085443, 0.15693406, 0.40094728, 0.219277, 0.93589883, 0.77317513, 0.49417053, 0.15493693, 0.16366992, 0.36719293, 0.20698284, 0.17390424] | 1e-07 | published model, equation, switching state or table-derived check |
| series_vs_independent_rank_one_solution | Eqs. (12)–(13), PDF p.5 | [0.025495623, 0.0049873847, 0.0030195045, 0.0023506931, 0.0017616934, 0.0013820468, 0.00097504865, 0.00080787374] | [0.025495623, 0.0049873847, 0.0030195045, 0.0023506931, 0.0017616934, 0.0013820468, 0.00097504865, 0.00080787374] | 1e-11 | published model, equation, switching state or table-derived check |
| figure5_midpoint_magnitude_dBS | Fig. 5(top), PDF p.6 | [-44, -50, -56] | [-41.908791, -51.376956, -55.963597] | 2.5 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Base full-bridge and output L use Table I. The small-signal age is locked at the published operating points with exact one-sample delay. Use the paper’s 1000-term truncation approximately as a symmetric 1001-term sum.
- The source single-frequency and multi-frequency admittance models are evaluated across and above Nyquist using the frequency sequence. Exact multiples of fs are approached one-sided to avoid a removable numerical singularity.
- No full switched replication of the laboratory injection traces is claimed. The paper’s midpoint analytical plot and direct closed-form equations are checked separately from truncation and controller crossover sensitivity.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (1920 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

局部导纳用于端口分析。采样频率的整倍数取单侧极限，原实验注入数据待比对。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for grid input highfreq. Input admittance (dBS); Admittance phase (deg) against Frequency (kHz).](../figures/model_response.png)

VSC 多频输入导纳的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
