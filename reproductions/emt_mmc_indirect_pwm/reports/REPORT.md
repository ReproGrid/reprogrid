# An Improved Indirect Pulsewidth Modulation Technique for Modular Multilevel Converters

[Paper](https://doi.org/10.1109/tpel.2023.3321759)

Independent numerical study of Load terminal voltage (kV), Circulating current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖半桥 MMC 改进间接 PWM。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| DiPWM_TableIII | Table III, PDF p.8 | [4.57, 1.067, 1.064, 3.1] | [4.1325556, 0.87064153, 0.86688071, 3.1947234] | [0.55, 0.24, 0.24, 0.55] | reported output or trend at the listed conditions |
| IndiPWM_TableIII | Table III, PDF p.8 | [3.95, 0.154, 0.113, 3.68] | [4.1635753, 0.19825598, 0.16664272, 3.9308286] | [0.55, 0.24, 0.24, 0.55] | reported output or trend at the listed conditions |
| I_IndiPWM_TableIII | Table III, PDF p.8 | [3.11, 0.124, 0.096, 3.08] | [3.2498635, 0.16053337, 0.13896883, 3.1902886] | [0.55, 0.24, 0.24, 0.55] | reported output or trend at the listed conditions |
| I_IndiPWM_SFR_TableIII | Table III, PDF p.8 | [3.3, 0.119, 0.084, 3.11] | [3.4113983, 0.17683421, 0.15404239, 3.1405608] | [0.55, 0.24, 0.24, 0.55] | reported output or trend at the listed conditions |
| I_IndiPWM_SFR_current_THD50 | Section V, PDF p.9 | 1.39 | 1.4686007 | 0.4 | reported output or trend at the listed conditions |
| IndiPWM_L13mH_current_THD50 | Section V Fig. 11, PDF pp.8–9 | 1.4 | 1.4256746 | 0.4 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use Table II simulation values and the original single-phase RL topology. Copy each capacitor's nominal DC voltage and precompute initial currents from the small-signal R–L steady state.
- Use uniform stable capacitor-voltage sorting on a single-edge carrier period. No energy reference PI or hardware losses are inferred. Study steady-state uses 80–120 ms after initialization.
- The open-loop sinusoidal voltage reference is normalized by either rated or current arm mean. Table III uses the physical output node of Fig. 1. The arm voltage difference in Eq. (5) is recorded separately.
- SFR-1 prefers previously switched-on cells via an additional sorting rule. Its undocumented selection thresholds are outside the four principal Table III cases.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (60006 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

预充和电感初值按公开工况推导。SFR-1 额外选管阈值和硬件实验留空。分别记录实际输出节点和两臂电压差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc indirect pwm. Load terminal voltage (kV); Circulating current (A) against Time (ms).](../figures/model_response.png)

半桥 MMC 改进间接 PWM的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
