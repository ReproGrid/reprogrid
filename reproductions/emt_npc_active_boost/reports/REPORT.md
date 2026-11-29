# Analysis and Design of a Novel Six-Switch Five-Level Active Boost Neutral Point Clamped Inverter

[Paper](https://doi.org/10.1109/tie.2019.2957712)

Independent numerical study of Filtered load voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖六开关升压 ANPC 的五级端口。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| terminal_states | Table I and Fig. 5 | [0.5, 0, 1, -0.5, 0, -1] | [0.5, 2.0241845e-16, 1, -0.5, 2.7755576e-16, -1] | 1e-12 | published model, equation, switching state or table-derived check |
| line_rms | Fig. 13(a) and Table VII | 230 | 230.06606 | 14 | reported output or trend at the listed conditions |
| levels | Fig. 13(a) | 5 | 5 | 0 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Table VII gives 380 V while Sec. V describes a 400 V DC-link in the 230 V case. Both values are frozen as their labeled diagrams. Modulation index is calculated from 230 Vrms and DC bus.
- The nominal resistor is 230²/1200 Ω within the printed 30–60 Ω range. The 100 nH charging loop falls in the article's 10 nH–1 µH range. Device resistance is assumed and thermal and reactive cases are excluded.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (40000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

额定阻性负载由 230 V 和 1.2 kVA 推得，充电限流电感取文中给定范围内的 100 nH。保留加载和量值假设。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for npc active boost. Filtered load voltage (V) against Time (ms).](../figures/model_response.png)

六开关升压 ANPC 的五级端口的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
