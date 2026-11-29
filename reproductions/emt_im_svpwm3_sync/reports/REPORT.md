# Hybrid Synchronized PWM Schemes for Closed-Loop Current Control of High-Power Motor Drives

[Paper](https://doi.org/10.1109/tie.2017.2686298)

Independent numerical study of Phase A differential voltage (V), Flux-linkage alpha (Wb). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖感应电机驱动的同步 SVPWM₃。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| modulation_residual | Eqs. (12)–(14) | 0 | 1.110223e-16 | 1e-12 | published model, equation, switching state or table-derived check |
| sampling_angles_deg | Table II | [10, 30, 50] | [10, 30, 50] | 1e-12 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the Table III 2.2 kW motor DC bus and 50 Hz operating-point parameters. Build the split winding T equivalent at a declared fixed 4% fundamental slip. That equivalent is a load boundary for voltage and flux tests.
- Implement Table II sample partition (01,12,27) in sector 1 and rotate through all six sectors. Compare Eq. (14)'s mapped modulation with the same switching schedule using an unmapped input saturated at 1. Use only the declared range for which the 20-degree segments have nonnegative dwell.
- For the scalar waveform check, flux linkage is the lossless integral of differential stator voltage as in the introductory flux-trajectory analysis. The closed-loop motor dynamics, rotor acceleration and BBCS pattern transfers are outside this bench.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (144000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

声明 4% 基波转差作为电气端口边界。复现覆盖调制系数和开关电压，速度闭环、BBCS 切换及转矩轨迹未验证。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for im svpwm3 sync. Phase A differential voltage (V); Flux-linkage alpha (Wb) against Time (ms).](../figures/model_response.png)

感应电机驱动的同步 SVPWM₃的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
