# Hybridized PWM Strategy for Three- and Multiphase Three-Level NPC Inverters

[Paper](https://doi.org/10.1109/tie.2023.3321999)

Independent numerical study of Neutral current (A), Upper minus lower (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三相和五相 NPC 中点平衡。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| preserved_average_pole_delta | Eq. (22) | 0 | 1.1449175e-14 | 1e-10 | published model, equation, switching state or table-derived check |
| balanced_charge_residual_C | Eqs. (13)–(21) | 0 | 0 | 1e-13 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the Table I load and two physical 500 uF capacitors with a floating midpoint and stiff 400 V outer rails.
- Use min–max injection, a zero initial duration of the optional (111) vector and Fig. 6 three-level sequencing. The symmetric half carrier is 1/(2 f_sw). Test at a declared 37 degree angle in the paper's m=0.5 mode, with both imbalance signs.
- Initial phase currents are derived from the published R–L load in balanced sinusoidal steady state. The duty calculation uses held initial currents. Finite current change and midpoint movement during the actual half-carrier are included in the native run.
- Check optional zero-vector reordering separately from the balancing calculation by holding it disabled. The rectifier/autotransformer impedance and laboratory waveforms are outside the frozen-rail bench.
- The workbench uses min(t2*(Uup+Ulow)/Ulow, t0*(Uup+Ulow)/Uup) as the maximum added middle-level duration. The printed equal-shortening approximation and its imbalance sweep are retained separately.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (4804 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

比较的是单个载波内的电荷和端口电压。参数表之外的充电源阻抗、实验全波形和可选开关排序不在本工况。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for hybrid npc balance. Neutral current (A); Upper minus lower (V) against Time (ms).](../figures/model_response.png)

三相和五相 NPC 中点平衡的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
