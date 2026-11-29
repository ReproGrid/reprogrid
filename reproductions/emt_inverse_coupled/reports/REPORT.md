# Analysis of a New Soft-Switched Step-Up Trans-Inverse DC/DC Converter Based on Three-Winding Coupled-Inductor

[Paper](https://doi.org/10.1109/tpel.2021.3103978)

Independent numerical study of Mode-II current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖Trans-inverse 升压的准谐振回路。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| natural_frequency | Eq. (1), Table II | 57456.197 | 57456.044 | 22 | published model, equation, switching state or table-derived check |
| critical_duty | Eq. (1), Fig. 2 and Section II | 0.43511408 | 0.43511524 | 0.002 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Equations follow the published Mode II referred network; physical C1 and Cc in series are wired in one probe, exact series equivalent in the second. A 25 V initial loop perturbation sets amplitude only.
- R_probe is a numerical/conduction-loss assumption. Full three-winding saturation, diode transitions and measured efficiency are outside this conditional conducting-state model.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (2401 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

局部导通态激励和等效损耗显式记录。三绕组非线性、全拓扑切换与效率不在覆盖范围。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for inverse coupled. Mode-II current (A) against Time (ms).](../figures/model_response.png)

Trans-inverse 升压的准谐振回路的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
