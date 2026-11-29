# Transformer Current Ringing in Dual Active Bridge Converters

[Paper](https://doi.org/10.1109/tie.2020.3040681)

Independent numerical study of Tank impedance (ohm). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖DAB 两种电感位置的磁路宽频阻抗。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| hv_peak_Hz | Fig. 12 and Sec. IV | 2000000 | 2400107.6 | 650000 | reported output or trend at the listed conditions |
| hv_valley_Hz | Fig. 12 and Sec. IV | 5000000 | 5740759.3 | 1300000 | reported output or trend at the listed conditions |
| lv_peak_Hz | Fig. 12 and Sec. IV | 20000000 | 17751389 | 3000000 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- This is the source's two Table I reduced magnetic tank networks as measured from the LV port. Rated converter voltage is unnecessary for small-signal impedance. Switch slew, gate resistance and common-mode paths are distinct and out of scope.
- The displayed resonance markers are approximate labels. Capacitor tolerance is scanned without altering the native comparison.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (1000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

独立扫描各自等效寄生电容。此处核验差模磁路，无开关瞬态驱动与共模路径。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for dab current ringing. Tank impedance (ohm) against Frequency (MHz).](../figures/model_response.png)

DAB 两种电感位置的磁路宽频阻抗的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
