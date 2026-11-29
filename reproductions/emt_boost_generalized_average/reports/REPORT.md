# High-Order Generalized Averaging Method for Power Electronics Modeling From DC to Above Half the Switching Frequency

[Paper](https://doi.org/10.1109/tpel.2024.3450712)

Independent numerical study of Boost inductor current (A), Boost output voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖Boost 广义平均与 CCM / DCM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| mean_steady_DC_voltage | Section V-D and Table 3, PDF p.8 | [48, 60] | [46.954978, 60.192185] | 1.5 | reported output or trend at the listed conditions |
| has_nonconduction_interval | Fig. 7 and description in Section V-D, PDF p.8–9 | [0, 1] | [0, 1] | 0 | reported output or trend at the listed conditions |
| DC_CCM_harmonic_balance | Eq. (67), PDF p.8 | 46.955431 | 46.954978 | 0.6 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Fig. 6 and Table 3 provide the complete simple power stage. Use measured bias-dependent capacitances. CCM uses synchronous output-side current; disable that switch and keep a unidirectional diode in DCM.
- Eq. (67) harmonic balance takes the primary PWM pulse centered at zero. Use 49 sidebands in both directions and scan truncation. The two frequency probes reproduce the declared injected frequencies only. The full hardware 1–180 kHz sweep and timing of the source signal generator are not assumed.
- Waveforms start at the calculated ideal steady voltage and current. Analytical steady operating point initializes each mode and is not used to fit the outputs.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (80000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

保留 10 kHz 与 150 kHz 的门极小信号探针，原文 1–180 kHz 完整硬件扫频仍待补。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for boost generalized average. Boost inductor current (A); Boost output voltage (V) against Time (ms).](../figures/model_response.png)

Boost 广义平均与 CCM / DCM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
