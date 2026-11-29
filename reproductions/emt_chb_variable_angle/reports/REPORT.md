# Variable-Angle Phase-Shifted PWM for Multilevel Three-Cell Cascaded H-Bridge Converters

[Paper](https://doi.org/10.1109/tie.2017.2652406)

Independent numerical study of CHB output voltage (V), Carrier phase shift (deg). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三单元 CHB 可变载波相角。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| balanced_half_angles_deg | Eq. (17), Fig. 5(a), PDF p.4,6 | [60, 120] | [60, 120] | 0.25 | published model, equation, switching state or table-derived check |
| frozen_phase_residual | Eqs. (18)–(19), PDF p.5 | 0 | 1.7763568e-14 | 1e-08 | published model, equation, switching state or table-derived check |
| fixed_peak_sideband_pct | Figs. 6–7 and Section V, PDF p.6–8 | 4 | 4.4326881 | 1 | reported output or trend at the listed conditions |
| variable_peak_sideband_pct | Figs. 6–7 and Section V, PDF p.6–8 | 1 | 1.5469805 | 0.65 | reported output or trend at the listed conditions |
| thd_variable_pct | Fig. 7(b), PDF p.7 | [1.65, 2.04, 2.51] | [0.9924593, 2.0663417, 2.6297993] | 0.9 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the published unipolar two-leg gate scheme. Phase-angle offsets update once per carrier period. The normalized reference is a continuous 50 Hz sinusoid in the nominal test; also test once-per-period held reference.
- A series RL harness uses assumed 12 Ω and 6 mH. The voltage/FFT experiment uses the published ideal DC sources. Load harness does not determine the ideal bridge voltage. Gate delay and deadtime are only assessed as isolated timing sensitivity.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (1204203 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

负载 RL 只用于电流端口测试。门极延迟与采样保持分别做扰动。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for chb variable angle. CHB output voltage (V); Carrier phase shift (deg) against Time (ms).](../figures/model_response.png)

三单元 CHB 可变载波相角的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
