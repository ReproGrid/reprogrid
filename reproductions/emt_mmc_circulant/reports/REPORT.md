# Inherent SM Voltage Balance for Multilevel Circulant Modulation in Modular Multilevel DC-DC Converters

[Paper](https://doi.org/10.1109/tpel.2021.3105122)

Independent numerical study of Circulant switch states. Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖循环调制的均压秩条件。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| table_i_1 | Table I, case 1 | 5 | 5 | 0 | published model, equation, switching state or table-derived check |
| table_i_2 | Table I, case 2 | 9 | 9 | 0 | published model, equation, switching state or table-derived check |
| table_i_3 | Table I, case 3 | 6 | 6 | 0 | published model, equation, switching state or table-derived check |
| table_i_4 | Table I, case 4 | 5 | 5 | 0 | published model, equation, switching state or table-derived check |
| table_i_5 | Table I, case 5 | 6 | 6 | 0 | published model, equation, switching state or table-derived check |
| table_i_6 | Table I, case 6 | 4 | 4 | 0 | published model, equation, switching state or table-derived check |
| native_sw_rates | Figs. 5–8 and 11–13 | [1333.3333, 2666.6667, 4000, 4000] | [1333.3333, 2666.6667, 4000, 4000] | 1e-07 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Table III 800 V, 4 kHz, and physical LLC components are used for the 6-cell fixtures. Cases 1–2 extrapolate the same component values to the 5- and 10-cell Table I patterns to exercise numerical ranks.
- The published LLC rectifier's load is unavailable, so use an explicit 5 Ω and start its smoothing capacitor at the Table III minimum 20 V. Initial SM voltages use Eq. (zero-stage condition) Vdc/(n+m) with a deterministic ±7.5% spread, not measured laboratory voltages.
- The single circulant window supports the rank claim and switching frequency. The long-term lab voltage-clustering magnitudes are not included. Gate dwell ratios are frozen and rank is independently challenged by varying them.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (234 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

Table I 前两组用 Table III 的电气参数外推至 5/10 个单元。负载和初值是显式假设，实验长时电容电压差尚未逐量确认。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Insertion-state grids for the six switching patterns of Table I.](../figures/model_response.png)

表 I 六组循环开关模式的子模块插入状态矩阵。
