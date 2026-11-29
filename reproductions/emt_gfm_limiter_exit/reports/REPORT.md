# Criteria for Grid-Forming Inverters Transitioning Between Current Limiting Mode and Normal Operation

[Paper](https://doi.org/10.1109/tpwrs.2024.3402012)

Independent numerical study of Grid-side P (pu). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖GFM 限流退出判据。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| exit_angle | Table I–II, Eq. (16) | [0.242, 0.303, 0.405, 0.508, 0.458, 0.535, 0.613] | [0.24178554, 0.30265002, 0.40475222, 0.50793651, 0.45797422, 0.5347668, 0.61252311] | 0.001 | published model, equation, switching state or table-derived check |
| exit_power | Table I–II, Eq. (17) | [1.171, 1.453, 1.909, 2.345, 1.403, 1.392, 1.378] | [1.1709297, 1.4529992, 1.9094604, 2.3452985, 1.4030305, 1.392342, 1.3781032] | 0.002 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The original positive-sequence equivalent is realized with voltage sources and the converter and grid impedances in series.
- The Table I stiff grid and Table II Rg = 0.02 are distinct. A 50 Hz base supplies the X-to-L conversion and is not used to choose the exit angle.
- Compare analytical columns and a measured physical current at the rounded source angle. Detailed PSCAD inner-loop post-fault dynamics and Fig. 3 absolute time are outside this equivalent.
- The virtual impedance ratio is not supplied in the selected analytical cases. Sweep 0.05, 0.2 and 1.0 on the P–delta curves.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (601 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

物理电路覆盖退出边界。完整 PSCAD 内环和故障清除时间未复算。换算频率取 50 Hz，虚拟阻抗 R/X 单列敏感性。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for gfm limiter exit. Grid-side P (pu) against Angle difference (rad).](../figures/model_response.png)

GFM 限流退出判据的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
