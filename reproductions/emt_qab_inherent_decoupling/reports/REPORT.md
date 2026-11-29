# A Multiactive Bridge Converter With Inherently Decoupled Power Flows

[Paper](https://doi.org/10.1109/tpel.2020.3006266)

Independent numerical study of Port 3 winding current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖四有源桥固有解耦。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| base_leakage_uH | Table II and Eq. (26) | 25 | 25 | 0.05 | published model, equation, switching state or table-derived check |
| zero_slave_coupling | Eqs. (20), (21), (24) | 0 | 0 | 1e-09 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the original four-bridge 8:8:8:8 ratio and Fig. 2 star equivalent. For zero leakage, port 1 directly fixes the star voltage as in Eq. (18). Other legs each use the Table II base leakage inductance.
- The operating phases follow Eq. (21) from the source's +800, -800 and -700 W operating point. All sensitivity runs hold those phases except for a declared 0.04 rad increment at port 2.
- DC port voltages are bounded by stiff sources for the original analytical port-power model, with magnetization omitted as in Eq. (9). This bench omits Fig. 8 low-frequency PI loops, input chokes and hardware loss/thermal data.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 8 saved arrays (72 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

验证四端口功率级和式 (4)、(9)、(18)、(20)–(25)。低频 PI、输入电感和热损耗需要另建。 另一路工作台记录中，模型间比较有 0 项超差，步长比较有 6 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 0 model-reference and 6 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Peak currents in ports 2–4 across leakage and modulation settings.](../figures/model_response.png)

不同漏感与调制设置下，第 2 至第 4 端口的电流绝对峰值。
