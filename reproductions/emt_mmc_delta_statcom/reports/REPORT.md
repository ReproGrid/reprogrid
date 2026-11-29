# Analysis of a Delta Modular Multilevel Converter for E-STATCOM Applications

[Paper](https://doi.org/10.1109/tpwrd.2025.3606853)

Independent numerical study of A phase injected current (kA), Circulating current (kA), Sum capacitor voltage (pu). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三角形 MMC E-STATCOM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| A_active_current_pu | Fig. 6(b), Sec. VI-A | 0.5 | 0.5 | 0.001 | published model, equation, switching state or table-derived check |
| A_circulating_rms_pu | Fig. 6(a), Sec. VI-A | 0 | 0 | 0.0001 | published model, equation, switching state or table-derived check |
| B_grid_rms_max_pu | Fig. 7(a,b), Sec. VI-B | 0 | 0 | 0.0001 | published model, equation, switching state or table-derived check |
| B_transfer_pu | Eq. (36), Fig. 7(c), Sec. VI-B | [0.4, 0] | [0.4, 0] | 0.0002 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use Fig. 2 averaged source topology, including both sets of R-L reactors, positive sequence grid, and the original delta branch orientation.
- Nominal cell voltage is undeclared. Use peak line voltage / N for the independent Eq. (50) energy demonstration, and sweep 0.9/1.0/1.1 of that choice.
- An ideal ESS offsets only average branch power. No switching, battery controller, transformer common mode or Case C sequence-priority logic is modeled.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (80002 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

VC² 通道记录等效储能，分析时开平方。原文未给出各 SM 的额定电容电压，按线电压峰值除以 N 建立参考并扫 ±10%。功率以 Table I 的 300 MVA 为基值。Fig. 1 的逐开关 ESS、Case C 和逐器件寄生另待公开设置。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc delta statcom. A phase injected current (kA); Circulating current (kA); Sum capacitor voltage (pu) against Time (ms).](../figures/model_response.png)

三角形 MMC E-STATCOM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
