# Modular Multilevel Converter With Sensorless Diode-Clamped Balancing Through Level-Adjusted Phase-Shifted Modulation

[Paper](https://doi.org/10.1109/tpel.2020.3041599)

Independent numerical study of Clamp inductor current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖MMC 相邻模块的物理二极管箝位。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| low_cell_high | Eq. (1), Fig. 2, Fig. 3 | [1, 1] | [1, 1] | 0 | published model, equation, switching state or table-derived check |
| upper_cell_high | Eq. (1), Fig. 2, Fig. 3 | [0, 1] | [0, 1] | 0 | published model, equation, switching state or table-derived check |
| equal_cell | Eq. (1), Fig. 2, Fig. 3 | [0, 1] | [0, 1] | 0 | published model, equation, switching state or table-derived check |
| offset_sums | Eqs. (7) and (8) | 0 | 1.7347235e-18 | 1e-12 | published model, equation, switching state or table-derived check |
| leg_level_count | Section V-B and Fig. 10 | 5 | 5 | 0 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Published Table II Lclamp=7.5 µH is used and the text distinguishes about 4.5 mF for each SM from 4.9 mF DC capacitors. The exact switch/diode drops and output load are unreported, so these are assumed and scanned.
- Three isolated two-cell fixtures test Eq. (1) with both initial orderings and no imposed arm load. A complete single-phase stage reproduces 4+4 modules and Fig. 10 carrier displacement. Its two line cycles cover output plateau and current paths, with a separate sensitivity in the small clamp fixture.
- The phase shifter and offset follow Eqs. (7) and (8). Fig. 11 long balancing times require the unreported exact load and initialization; the native bench demonstrates the switching mechanism over the declared duration.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (4323 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

12 Ω 负载、二极管正向压降和电阻是显式假设。长时均压与温升需完整原始负载和控制记录。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc diode clamp. Clamp inductor current (A) against Time (ms).](../figures/model_response.png)

MMC 相邻模块的物理二极管箝位的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
