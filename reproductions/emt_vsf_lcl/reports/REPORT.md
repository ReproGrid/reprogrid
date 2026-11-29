# Optimal Periodic Variable Switching PWM for Harmonic Performance Enhancement in Grid-Connected Voltage Source Converters

[Paper](https://doi.org/10.1109/tpel.2022.3141268)

Independent numerical study of DM peak amplitude (V), CM peak amplitude (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖变频 SPWM 与并网 LCL。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| resonance_ratio | Table I, Eq. (17) | 0.219 | 0.21909344 | 0.0005 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The source's 700 V DC terminal is stiff. The three-wire LCL is undamped as in Eq. (16) and uses the published inductor and capacitor values.
- The reference amplitude and phase follow the balanced LCL steady-state phasor at the published P operating point with unity grid power factor. SPWM uses continuous phase comparison sampled on the stated control tick.
- Figure 5 prints the carrier center and deviation. The selected rendering does not specify the profile repetition frequency. Declare 150 Hz and check 300 Hz separately, without estimating the frequency by matching the spectrum.
- Run fixed, sinusoidal and triangular carriers on the same substrate. Source comparison is the Table I resonance ratio and the physical transadmittance in Eq. (16). Compare spectra against an independent carrier integration, leaving paper-specific spectral peaks and optimized filter designs unclaimed.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 5 saved arrays (405 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

原文图 5 选定实施段缺少调频重复频率。并排记录 150 和 300 Hz，未用原图频谱反求。范围是 SPWM 的频谱和 LCL，并网内环及 Table II 的优化方案待补。 另一路工作台记录中，模型间比较有 1 项超差，步长比较有 0 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 1 model-reference and 0 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Numerical model output for vsf lcl. DM peak amplitude (V); CM peak amplitude (V) against Frequency (kHz).](../figures/model_response.png)

变频 SPWM 与并网 LCL的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
