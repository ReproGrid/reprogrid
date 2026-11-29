# Modular Multilevel Converter (MMC) Modeling Considering Submodule Voltage Sensor Noise

[Paper](https://doi.org/10.1109/tpel.2020.3008524)

Independent numerical study of Pickup voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖MMC 电容耦合的传感器噪声。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| lumped_tau_us | Eq. (2), Table I | 50 | 50.04995 | 0.251 | published model, equation, switching state or table-derived check |
| lumped_alpha_V | Eqs. (7)–(8), Table I | 12.5 | 12.47505 | 0.035 | published model, equation, switching state or table-derived check |
| average_alpha_V | Fig. 4, §IV model validation | 3 | 3 | 2e-06 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the paper's single pickup capacitor, high resistor on either side of the pickup node and the low output resistor. The input treats PWM as an ideal square voltage with centered off period as in Fig. 3.
- Duty sequence is a declared identification stimulus. The first two periods precondition the sensor. Compare sampled average pickup against the exact R network; Eq. (7) is evaluated separately as a first-order approximation.
- In the Fig. 4 average noise block use the validation section's alpha = 3. Individual parasitic sensor coupling capacitances and the complete NL-PWM MMC station are outside the sensor benchmark.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (4650 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

开关占空比序列为声明的探针。0.5 pF 以两只 1 pF 串联实现。完整多子模块均压环不在这套传感器模型内。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc sensor noise. Pickup voltage (V) against Time (ms).](../figures/model_response.png)

MMC 电容耦合的传感器噪声的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
