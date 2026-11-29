# Bridgeless PFC Topology Simplification and Design for Performance Benchmarking

[Paper](https://doi.org/10.1109/tpel.2020.3028419)

Independent numerical study of Crest inductor waveform (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三类双向无桥 PFC 的开关电压应力。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| max_switch_stress_V | Sec. III-C and Fig. 8 | [351, 351, 271] | [350.91883, 350.91883, 270.91883] | 0.7 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Table IV sets 110 µH and the output capacitors. One switching cycle at each grid crest uses stiff DC output boundaries; the original rectifier, switch, inductor and output-diode paths are connected explicitly.
- 45 kHz is the selected local switching clock, with separate 40–50 kHz sensitivity. Duty is determined by the printed peak-current equation. Its design efficiency is not a device loss model.
- The frequencies implied by the two printed L bounds are shown as separate diagnostics, including the circuit-based ramp-condition bound. The workbench tests the electrical DCM conditions and not the cost model or device temperature results.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (36 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

45 kHz 是显式工况假设，用于验证半周期峰值包络和电压路径。假设、临界电感敏感性和反算频率已记录。完整线周期、效率与热实验不在覆盖范围。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Crest-cycle inductor peak current and reverse switch voltage for three circuit layouts at two input levels.](../figures/model_response.png)

三种拓扑在两档输入下的电网峰值工况，分别给出电感峰值电流与开关反向电压。
