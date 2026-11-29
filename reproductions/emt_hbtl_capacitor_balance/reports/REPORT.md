# Zero-Voltage Switching PWM Strategy Based Capacitor Current-Balancing Control for Half-Bridge Three-Level DC/DC Converter

[Paper](https://doi.org/10.1109/tpel.2017.2659648)

Independent numerical study of Capacitor current RMS (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖隔离半桥三电平的电容电流。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| fig6_conventional_RMS_difference_A | Fig. 6, Eqs. (7)–(9), PDF p.4,9 | 1.77 | 1.7694553 | 0.2 | reported output or trend at the listed conditions |
| fig8_conventional_RMS_A | Section V-A and Fig. 8(a), PDF p.10 | [3.05, 5.11] | [2.998053, 4.7675083] | 0.45 | reported output or trend at the listed conditions |
| fig8_balanced_RMS_A | Section V-A and Fig. 8(b), PDF p.10 | [4.2, 4.2] | [3.9823019, 3.9823019] | 0.45 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use real split-C electrical branches, a 60 μH supply inductance, four isolated primary switches with the published 400 ns command dead time, the paper's series capacitor and 25:8 transformer with leakage, a four-diode rectifier and the complete LO/CO filter.
- Use design duty from Eq. (17), assuming d2 = 1−d1 for the conventional fixture. The averaged balancing test exchanges the narrow and wide primary rail pulse allocations on every second carrier period while retaining the same nominal converter voltage. It is a mirrored allocation test, not a ZVS parasitic reconstruction.
- Measured nonlinear Coss and gate-driver data are unavailable. The paper's analytical RMS uses constant input and output current in CCM. Scan ±10% of input current and log the corresponding readout independently.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (41 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

电荷分配试验采用理想导通过渡。电容寄生、Coss 的非线性和 ZVS 硬件结论待证。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for hbtl capacitor balance. Capacitor current RMS (A) against Output power (W).](../figures/model_response.png)

隔离半桥三电平的电容电流的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
