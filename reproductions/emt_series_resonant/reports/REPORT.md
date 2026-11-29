# A 1-MHz Series Resonant DC–DC Converter With a Dual-Mode Rectifier for PV Microinverters

[Paper](https://doi.org/10.1109/tpel.2018.2876346)

Independent numerical study of Resonant inductor current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖1 MHz 谐振变换器的双模式整流。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| frequency_Hz | Table IV and Sec. II | 1000000 | 996666.91 | 10000 | published model, equation, switching state or table-derived check |
| A | Fig. 25(a) and Eq. (3) | 170 | 169.99427 | 17 | reported output or trend at the listed conditions |
| D | Fig. 25(d) and Eq. (3) | 250 | 249.99157 | 25 | reported output or trend at the listed conditions |
| F | Fig. 25(f) and Eq. (3) | 220 | 219.99258 | 22 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- A, D and F are the endpoint HBR/FBR gain cases. The initial resonant capacitor voltage follows printed Eq. (3) using the measured operating power. Agreement in power from these initial conditions tests the first switching cycles, not an independent power prediction.
- The complete DMR path retains two anti-series switches and four output diodes. Diode forward drop is an assumption. Intermediate dwell settings and hardware mains regulation are outside this fixture.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (2163 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

D/F 的全桥原生二极管切换未收敛，已存到 cases/series_resonant/diagnostics_full_bridge，独立理想模型结果仍可复跑。未改参数来消除差异。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for series resonant. Resonant inductor current (A) against Time (ms).](../figures/model_response.png)

1 MHz 谐振变换器的双模式整流的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
