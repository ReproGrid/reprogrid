# Carrier-Based PWM Overmodulation Strategies for Five-Phase Inverters

[Paper](https://doi.org/10.1109/tpel.2020.3034170)

Independent numerical study of Pole A (V), Pole B (V), Pole C (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖五相逆变器扩展线性 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| linear_radius | Eq. (8) | 0.526 | 0.52573111 | 0.0005 | published model, equation, switching state or table-derived check |
| extended_radius | Eq. (29) | 0.616 | 0.61553671 | 0.0005 | published model, equation, switching state or table-derived check |
| extended_fundamental_error | Eqs. (4), (9), (15)–(25) | 0 | 1.1957468e-16 | 1e-12 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Keep Table III's 100 V, 5 kHz, five half bridges and 1100 uF capacitor. Use the Table II primary subspace stator resistance and inductance as a held electrical load fixture for the one-carrier voltage geometry.
- Use the closest feasible m3 by solving all pairwise leg inequalities in Eq. (9). This is the geometric minimum-norm problem underlying the paper's closed form. Optimize m3 only, then calculate the common offset from Eq. (32).
- Use the same voltage command with m3 set to zero and duty saturation for comparison. The carrier fixture excludes 1.6 microsecond device deadtime, motor state coupling and the experimental optical acquisition chain.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 12 saved arrays (14412 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

原文机器的主子空间绕组参数用于单载波电气边界。动态磁链、子空间耦合与器件死区待补。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for fivephase extended pwm. Pole A (V); Pole B (V); Pole C (V) against Time (µs).](../figures/model_response.png)

五相逆变器扩展线性 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
