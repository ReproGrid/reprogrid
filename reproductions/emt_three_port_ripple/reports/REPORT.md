# Three-Port High Step-Up and High Step-Down DC-DC Converter With Zero Input Current Ripple

[Paper](https://doi.org/10.1109/tpel.2020.3007959)

Independent numerical study of Low-port current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖三端口 DC/DC 的辅助绕组抑制输入纹波。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| gain_values_V | Eq. (4), (13)–(14), and Table IV | [304, 240] | [304, 240] | 0.015 | published model, equation, switching state or table-derived check |
| switch_stress_V | Eq. (6), (17), and Table IV | [80, 60] | [80, 60] | 0.015 | published model, equation, switching state or table-derived check |
| stage1 | Eqs. (24)–(26), Fig. 10(b) | 0 | 0.12856155 | 0.22 | published model, equation, switching state or table-derived check |
| stage2 | Eqs. (30)–(34), Fig. 11(b) | 0 | 0.022523297 | 0.22 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The study verifies the tertiary cancellation condition in the conducting on window, with the secondary winding open according to the original mode. Note the linear frequency-local quasi-static treatment of the two auxiliary capacitors in the source derivation.
- The original switching frequency, on-times, magnetic turns, leakage and actual finite 220/100 µF capacitor values are preserved. The 2% turns perturbation is a separate control condition.
- The original common source and the other power paths run outside the on-state window. Published full buck, boost and cross-stage regulation and efficiency are outside this submodel.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (1443 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

上电及两个高压端全周期耦合待补。真实辅助电容引入小纹波，保留源文准静态假设和敏感性。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for three port ripple. Low-port current (A) against Time (ms).](../figures/model_response.png)

三端口 DC/DC 的辅助绕组抑制输入纹波的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
