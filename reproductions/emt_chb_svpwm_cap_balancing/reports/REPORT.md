# Space Vector Pulsewidth Modulation Strategy for Multilevel Cascaded H-Bridge Inverter With DC-Link Voltage Balancing Ability

[Paper](https://doi.org/10.1109/tie.2022.3158005)

Independent numerical study of Phase A current (A), Selected A-cell voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖七电平 CHB 的 SVPWM 均压。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| selected_voltage_vector_error | Eqs. (5)–(16), Figures 3–5 | 0 | 1.4210855e-14 | 1e-08 | published model, equation, switching state or table-derived check |
| minimum_source_imbalance_regret | Eqs. (17)–(20) | 0 | 0 | 1e-09 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Build Fig. 1's seven-level three-phase CHB and Table I's 2.4 mF per cell with the published 0.1 ohm and 1 mH load from the Fig. 10 study.
- Use the source's 160 V reference magnitude and the angles from Fig. 3. The individual starting capacitor voltages and current samples are declared tests for one carrier, with scaled initial imbalance.
- Implement Fig. 4's three scenarios in the first three-level group. A negative solution duty switches to the lower voltage cell and opposite polarity. Evaluate charge based on current into the capacitor, opposite to the AC power exported by the bridge.
- Over this single carrier, omit the unprinted front-end charging impedance and hold rectifiers disconnected. This confirms local vector selection and capacitor-voltage effect. It does not cover repeated multi-group scheduling or the coupled DAB experiment in Fig. 11.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 18 saved arrays (14418 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

初始电容离散和电流为声明输入。所验证的是首级、单载波充放电，未跨越前端整流和多级持续均压的范围。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for chb svpwm cap balancing. Phase A current (A); Selected A-cell voltage (V) against Time (µs).](../figures/model_response.png)

七电平 CHB 的 SVPWM 均压的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
