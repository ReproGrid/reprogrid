# A Dual Active Bridge Converter With an Extended High-Efficiency Range by DC Blocking Capacitor Voltage Control

[Paper](https://doi.org/10.1109/tpel.2017.2746518)

Independent numerical study of Bridge Vcd (V), Transformer secondary (V), Link current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖DAB 隔直电容半压偏置。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| secondary_block_bias_2pu | Fig. 2(b), Table III | 57.142857 | 57.142857 | 0.3 | published model, equation, switching state or table-derived check |
| matched_transformer_voltage_peak | Fig. 13, Table III | 57.142857 | 57.142857 | 0.6 | imposed condition, tracking or synthetic recovery |
| matched_link_wave_difference | Fig. 13(a,c) and (b,d) | 0 | 1.7763568e-14 | 1e-09 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Build the Fig. 1(a) series leakage inductor, two blocking capacitor banks, 3.5:1 ideal transformer and both bridges with Table III parameters.
- Run the Fig. 2(a) conventional mode and Fig. 2(b) clamped secondary D terminal. Initialize the physical secondary capacitor at the source's expected DC bias and the primary capacitor at zero. Both capacitors follow EMT charge dynamics.
- The paper's Fig. 13 operating points are compared under the same declared phase shifts, since the precise commands are unprinted. The measured ZVS transients and efficiency curves depend on deadtime and device capacitances and are outside this ideal-bus benchmark.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (38400 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

对照只覆盖指定的开关级、隔直电容和漏感电流。实测效率和关断过程中的 Coss、死区需要独立器件波形。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for dab blocking bias. Bridge Vcd (V); Transformer secondary (V); Link current (A) against Time (µs).](../figures/model_response.png)

DAB 隔直电容半压偏置的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
