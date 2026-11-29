# Variable Time-Stepping Modular Multilevel Converter Model for Fast and Parallel Transient Simulation of Multiterminal DC Grid

[Paper](https://doi.org/10.1109/tie.2018.2880671)

Independent numerical study of Arm current (A), Local step (ns). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖MMC 变步长与子模块盖章。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| eq9_nodal_volts | Eq. (9), Fig. 3, PDF p.3–4 | [[1000, 1000.0068], [1000, 0.0068004], [1000.0002, 1000.007], [1000, 0.0068004]] | [[1000, 1000.0068], [1000, 0.0068004], [1000.0002, 1000.007], [1000, 0.0068004]] | 4e-06 | published model, equation, switching state or table-derived check |
| eq6_AM_weights | Eq. (6), PDF p.2 | [9, 19, -5, 1] | [9, 19, -5, 1] | 5e-11 | published model, equation, switching state or table-derived check |
| lcl_vts_lte_order | Eqs. (5)–(6) and Fig. 8(c), PDF p.2,7 | 3 | 3.0948553 | 0.18 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- TSSM submodule matrix in Eq. (9) and its undelayed local eliminated branch. Eq. (6) printed uniform weights generalized using Eq. (4) at nonuniform steps.
- No device-level nine-level benchmark netlist or BSM 300GA 160D extracted nonlinear parameters. Use openly specified Appendix SM capacitance and arm inductance, with separately stated local current and off-resistance probes.
- No GPU speedup comparison. Ranges and acceptance criterion are used to test a reusable integration block.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (486 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

非线性 IGBT 和多端系统 GPU 性能仍缺源网表与器件模型。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc vts. Arm current (A); Local step (ns) against Time (µs).](../figures/model_response.png)

MMC 变步长与子模块盖章的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
