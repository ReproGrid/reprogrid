# Variable Switching Frequency PWM for Three-Phase Four-Wire Split-Capacitor Inverter Performance Enhancement

[Paper](https://doi.org/10.1109/tpel.2021.3089610)

Independent numerical study of Phase A peak-to-peak ripple (A), Phase B peak-to-peak ripple (A), Phase C peak-to-peak ripple (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖四线分裂母线变频 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| normalized_baseline_max | Eqs. (6)–(7) | 0.5 | 0.5 | 1e-12 | published model, equation, switching state or table-derived check |
| optimal_ripple_nonlimited_range | Eq. (14), Fig. 11(a,b) | 0 | 1.9984014e-15 | 1e-10 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the full Fig. 18 three-phase four-wire topology and Table II R-L plus parallel R-C load. The main circuit carries the actual midpoint and two 2 mF capacitors.
- For the separate Eq. (14) test hold the split midpoint voltage, retaining the exact switched legs and load. Compute the three independent frequencies at m=0.3, 0.4 and 0.5. For the large-index leg limit the frequency deviation as in Eq. (20), with mean gain k=1.
- Measure per-carrier ripple after removing the phase fundamental. The laboratory's transistor loss curve and efficiency comparison are outside this electrical-ripple experiment.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (8002 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

对照的是电流纹波包络、平均开关频率和实际中点差压。器件损耗及效率图仍需器件曲线。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for four wire vsf ripple. Phase A peak-to-peak ripple (A); Phase B peak-to-peak ripple (A); Phase C peak-to-peak ripple (A) against Time (ms).](../figures/model_response.png)

四线分裂母线变频 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
