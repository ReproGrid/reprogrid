# Pulsewidth Modulated Three-Level Buck Converter Based on Stacking Switch-Cells for High Power Envelope Tracking Applications

[Paper](https://doi.org/10.1109/tpel.2021.3131215)

Independent numerical study of Switch node and output (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三电平堆叠 Buck。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| low_high_rails_V | Fig. 6 and Fig. 18, PDF p.4,9 | [0, 15, 15, 30] | [0, 15, 15, 30] | 0.15 | imposed condition, tracking or synthetic recovery |
| quarter_power_boundary_W | Eqs. (4)–(5) and Fig. 15, PDF p.8 | 22.5 | 22.5 | 0.01 | published model, equation, switching state or table-derived check |
| maximum_output_power_W | Eq. (5) and Fig. 15, PDF p.8 | 90 | 90 | 0.01 | published model, equation, switching state or table-derived check |
| filter_cutoff_MHz | Fig. 14, PDF p.7 | 3 | 3.003703 | 0.3 | published model, equation, switching state or table-derived check |
| half_rail_peak_power_W | Fig. 15 and Eq. (4), PDF p.8 | 22.5 | 22.5 | 0.35 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Fig. 5 and 6 stacked states are applied to the fourth-order Fig. 14 output network. Three discrete switch-node levels and power-supply currents are exposed.
- Both DC supplies are stiff with no losses. Scope excludes the efficiency measurement, MOSFET capacitance and 64-QAM envelope source file. The Fig. 20 single-tone offset and frequency are published; 10 V amplitude is approximate.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (2808 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

器件寄生电容、效率及原 64-QAM 激励未纳入。正弦示例振幅为单列读图假设。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for stacked buck. Switch node and output (V) against Time (µs).](../figures/model_response.png)

三电平堆叠 Buck的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
