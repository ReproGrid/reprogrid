# Moving Discretized Control Set–Model Predictive Control for Dual-Active Bridge With the Triple Phase Shift

[Paper](https://doi.org/10.1109/tpel.2019.2962838)

Independent numerical study of DC-link voltage (V), Leakage current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖DAB 三移相开关及平均电流。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| tps_tableII_mode_I | Fig. 2 and Tables I–II, PDF p.3–4 | 1.28 | 1.28 | 0.015 | published model, equation, switching state or table-derived check |
| tps_tableII_mode_II | Fig. 2 and Tables I–II, PDF p.3–4 | 4.701875 | 4.701875 | 0.015 | published model, equation, switching state or table-derived check |
| tps_tableII_mode_III | Fig. 2 and Tables I–II, PDF p.3–4 | 0.9 | 0.9 | 0.015 | published model, equation, switching state or table-derived check |
| tps_tableII_mode_IV | Fig. 2 and Tables I–II, PDF p.3–4 | 4.4924 | 4.4924 | 0.015 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Public Table IV hardware L/R/C and turns. Keep both DC capacitors and implement differential transformer leakage with current sign from input to output. Paper Table II assumes ideal switching and neglects resistance for its analytic current.
- Finite deadtime effects use an explicitly labeled local voltage-direction branch; diode, IGBT switching and sensor dynamics are only available as data-sheet types. Closed-loop experimental traces with compensation need additional timing and current measurements.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 5 saved arrays (2427 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

继电量化以外的门极驱动、真实死区续流和实验数据未提供。已保存脉宽和电阻敏感性。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for dab tps mpc. DC-link voltage (V); Leakage current (A) against Time (ms).](../figures/model_response.png)

DAB 三移相开关及平均电流的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
