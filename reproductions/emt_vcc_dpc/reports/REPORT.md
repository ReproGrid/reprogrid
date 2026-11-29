# Vector Current Control Derived from Direct Power Control for Grid-Connected Inverters

[Paper](https://doi.org/10.1109/tpel.2018.2883507)

Independent numerical study of Direct current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖无 PLL 的三相瞬时功率反馈。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| steady_currents | Fig. 3(b)–(c) | [5, 0, 10, 0] | [5, 0, 10, 0] | 0.45 | imposed condition, tracking or synthetic recovery |
| steady_powers | Fig. 3(d)–(e) | [1200, 0, 2400, 0] | [1166.7262, 0, 2333.4524, 0] | 110 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Only the absolute time origin changes for compact simulation; the step magnitudes and physical VSI settings follow Fig. 3 and Table I. The original tracking PI gains are unavailable. A 200 Hz design bandwidth (1/50 of the switching frequency) is declared and scanned, independent of Figure 3 settling times.
- Current references are mapped to p and q with the original balanced grid voltage. The native feedback uses measured instantaneous abc signals reduced algebraically to alpha-beta and does not include a PLL.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (4000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

论文 PI 数值未公开，200 Hz 带宽属于显式设计假设，只核验源图平台和稳态。单步 0.18 s 原生轨迹已回读，减半步长超出本批单工况自动复跑上限。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for vcc dpc. Direct current (A) against Time (ms).](../figures/model_response.png)

无 PLL 的三相瞬时功率反馈的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
