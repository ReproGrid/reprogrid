# Unified Modular State-Space Modeling of Grid-Connected Voltage-Source Converters

[Paper](https://doi.org/10.1109/tpel.2020.2965941)

Independent numerical study of Filter capacitor (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖统一状态空间的原生 LCL 模态。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| modal_shift_Hz | Eq. (73a) | 50 | 50 | 1e-06 | published model, equation, switching state or table-derived check |
| filter_mode_Hz | Table I and Eqs. (73)–(74) at passive port boundary | 1175.4372 | 1175.4372 | 1e-06 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The small-signal AC port fixture uses the original converter and weak-grid filter values. The converter and infinitesimal grid voltage are imposed boundary conditions. The DC capacitor and PLL/outer control contributions do not enter this passive boundary.
- The native waveform verifies modal extraction and frequency translation. Published 37 Hz closed-loop instability and multi-loop damping figures require the complete active state-space implementation and are outside this circuit's scope.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (10501 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

该物理端口未接主动控制器。原文 37 Hz 闭环弱网不稳定与多环阻尼不在本次结果内。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for vsc unified ss. Filter capacitor (V) against Time (ms).](../figures/model_response.png)

统一状态空间的原生 LCL 模态的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
