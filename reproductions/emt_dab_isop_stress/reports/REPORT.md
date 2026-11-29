# A Topology-Constraint-Preserving Digital Model of ISOP-DAB Converters for Current Stress Assessment in MVDC-Fed EV Charging

[Paper](https://doi.org/10.1109/tte.2026.3750296)

Independent numerical study of Leakage current (A), DC input voltages (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖ISOP-DAB 三模块电流应力与离散能量。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| Eq1_input_series | Fig. 2 and Eq. (1) | 0 | 5.6843419e-14 | 1e-09 | published model, equation, switching state or table-derived check |
| Eq31_discrete_energy | Eq. (31) with Eq. (32) | 0 | 1.3917903e-15 | 1e-09 | published model, equation, switching state or table-derived check |
| Eq31_zero_input_nonincrease | Eq. (31), zero input | 0 | 0 | 1e-12 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use Table I component measurements. Fig. 5(a) gives about 0.04 cycles from the lag of the orange and green switching plateaus (about 9 to 10 horizontal pixels per 240-pixel period on the archival crop). Commands of the other two bridges were not given, so all three receive that common SPS command.
- Represent the 900 W scale by a 4 ohm load from the declared 60 V class voltage and nominal power. This is an excitation assumption, with no fit to Table II. Its hardware IVS controller and per-module full timing are still required to reproduce the printed lab columns.
- Solve the continuous periodic state from the input-series constraint. Compare the full BE equations to their N-dimensional elimination and independently compare the switched workbench to the exact continuous event solution.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (1203 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

Fig. 5(a) 读出首模块约 0.04 周期相移，另两模块采用共用命令。4 Ω 是测试负载假设。原 IVS 控制命令和三模块实验对照需更多公开数据。 另一路工作台记录中，模型间比较有 1 项超差，步长比较有 1 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 1 model-reference and 1 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Numerical model output for dab isop stress. Leakage current (A); DC input voltages (V) against Time (ms).](../figures/model_response.png)

ISOP-DAB 三模块电流应力与离散能量的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
