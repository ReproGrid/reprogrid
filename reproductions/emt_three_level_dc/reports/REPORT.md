# A Model Predictive Current Controlled Bidirectional Three-Level DC/DC Converter for Hybrid Energy Storage System in DC Microgrids

[Paper](https://doi.org/10.1109/tpel.2018.2873765)

Independent numerical study of Storage inductor current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三电平混合储能 DC/DC 的真实选路。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| upper_22 | Fig. 2 and Table II | [25, 0] | [25, 0] | 0.16 | published model, equation, switching state or table-derived check |
| lower_22 | Fig. 2 and Table II | [25, 0] | [25, 0] | 0.16 | published model, equation, switching state or table-derived check |
| full_27 | Fig. 2 and Table II | [50, 0] | [50, 0] | 0.16 | published model, equation, switching state or table-derived check |
| upper_22_ripple | Eq. (1) and Table II | [0.132, 0.54545455] | [0.13200002, 0.54545458] | 0.035 | published model, equation, switching state or table-derived check |
| lower_22_ripple | Eq. (1) and Table II | [0.132, 0.54545455] | [0.13200002, 0.54545458] | 0.035 | published model, equation, switching state or table-derived check |
| full_27_ripple | Eq. (1) and Table II | [0.621, 0.66666667] | [0.62100006, 0.66666669] | 0.035 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The original 50 V/12 V stores, 29 F ultracapacitor and both inductors are wired. Workbench applies the positive-load steady states and Eq. (6) duty, with the two neutral-point vectors run separately. Short single cycles isolate voltage state and ripple.
- Initial current in stage 1 is the stated 2.5 A rated current; stage 2 at 1.25 A is an explicit simultaneous charge condition. Unknown losses and the digital search resolution are recorded separately. The full load-reversal control and neutral-point startup are outside this fixture.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (291 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

按源式稳态占空比和明确初始电流运行一周期。电流反转和实际数字优化分辨率仍有资料缺口。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for three level dc. Storage inductor current (A) against Time (ms).](../figures/model_response.png)

三电平混合储能 DC/DC 的真实选路的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
