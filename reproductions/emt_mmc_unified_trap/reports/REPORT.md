# Modeling and ZVS Operation of the Isolated Modular Multilevel DC–DC Converter With a Unified Trapezoidal Wave Modulation

[Paper](https://doi.org/10.1109/tpel.2024.3384575)

Independent numerical study of MMC arm voltages (V), Transformer current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖双 MMC 的统一梯形调制。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| fig20__arm_levels | Eq. (7), Fig. 20, Table IV | [3, 4] | [3, 4] | 0 | published model, equation, switching state or table-derived check |
| fig21__arm_levels | Eq. (7), Fig. 21, Table IV | [3, 4] | [3, 4] | 0 | published model, equation, switching state or table-derived check |
| fig21__power | Table V (r1=r2=0.20, m=1), operating phase in Fig. 21 | 1940 | 2176.7313 | 300 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Both published steady UTW shapes and phase shifts use m=1. Eq. (7) supplies integer insertion. Stiff-link periodic inductance current and rated 2 kW average arm current initialize the native devices. SM capacitor voltages are allowed to evolve.
- Total referred inductance includes the two tabulated arm impedances, leaving Llk=Lsum-Lp-Ls/n² at the transformer. Arm series resistance and cell commutation details are not listed; assumed R and cell spread are declared.
- The main check covers stage count and AC port power. Ideal current sign at transitions is retained as a diagnostic; device-level Coss-dependent turn-on is not inferred.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (2882 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

源图的边沿电流与理想开通极性逐项留档。电容初值及桥臂导通电阻假设单列。原始器件 Coss、时延及 HSS 全扫描未覆盖。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc unified trap. MMC arm voltages (V); Transformer current (A) against Time (ms).](../figures/model_response.png)

双 MMC 的统一梯形调制的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
