# Direct Pulsewidth Modulation Technique for Modular Multilevel Converters Based on Full-Bridge Submodules

[Paper](https://doi.org/10.1109/tpel.2024.3459052)

Independent numerical study of Differential arm voltage (kV), Circulating current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖全桥 MMC 直接 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| k_N4_values | Eq. (19) text example, PDF p.6 | [0.6, 0.33333333, 0.14285714] | [0.6, 0.33333333, 0.14285714] | 1e-12 | published model, equation, switching state or table-derived check |
| OPV_vdiff_2nd_per_unit | Table II and Fig. 6, PDF p.6 | 0 | 3.9714789e-05 | 0.0003 | published model, equation, switching state or table-derived check |
| OCC_vsum_harmonic_peak | Table II and Fig. 6, PDF p.6 | 0 | 0 | 0.0003 | published model, equation, switching state or table-derived check |
| cell_nominal_voltage_V | Fig. 11(c) and Eq. (3), PDF p.4,8 | 910 | 909.09091 | 12 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Equation (12) unipolar comparison used for the one active PWM cell per arm, with insertion counts from Eqs. (5)–(6). Negative insertion supported as per Fig. 1.
- Harmonic checks use held fractional insertion and equal cell voltages. The phase bench uses Table IV C, L, and passive AC load. Assumed arm resistance and the external current/energy initialization are scanned.
- The source paper has a full three-phase system. Local arm model results validate the mode and its implementation boundary. No hardware experiment or cable model is claimed.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (40002 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

母线比例、负载、桥臂电感及电容遵循 Table IV 和 Eq. (19)。桥臂电阻和初始电流按预先声明的规则计算和扫描。物理器件寄生及硬件波形在当前范围之外。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc direct pwm. Differential arm voltage (kV); Circulating current (A) against Time (ms).](../figures/model_response.png)

全桥 MMC 直接 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
