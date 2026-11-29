# A Parallel Input and Versatile Output Dual Active Bridge Converter

[Paper](https://doi.org/10.1109/tpel.2024.3509529)

Independent numerical study of Leakage current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖PIVODAB 四模式重接与功率。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| I_1500 | Table I and Eq. (1) | 11029.412 | 11029.412 | 1e-07 | published model, equation, switching state or table-derived check |
| II_750 | Table I and Eq. (1) | 11029.412 | 11029.412 | 1e-07 | published model, equation, switching state or table-derived check |
| III_750 | Table I and Eq. (1) | 11029.412 | 11029.412 | 1e-07 | published model, equation, switching state or table-derived check |
| IV_375 | Table I and Eq. (1) | 11029.412 | 11029.412 | 1e-07 | published model, equation, switching state or table-derived check |
| II_600 | Table I and Eq. (1) | 8823.5294 | 8823.5294 | 1e-07 | published model, equation, switching state or table-derived check |
| Fig15f_600V | Fig. 15(f) and Sec. IV-A | 8800 | 8823.5294 | 300 | reported output or trend at the listed conditions |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the Table III value 255 µH with the 28:14:14 windings. Build both synchronous and complementary operation. The low-frequency aux switches are fixed as their series/parallel wiring configuration in each project.
- The four secondary windings use 1 mΩ series regularization to resolve parallel ideal constraints; a 2 mΩ sensitivity is provided at nominal mode I. This value represents numerical conditioning, not a measured loss.
- The model uses the SPS ideal stage; it does not implement the paper's efficiency optimization, loss model or dynamic handover.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 5 saved arrays (40 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

寄生参数缺失。变压器小电阻作数值敏感性独立报告。控制调度和损耗未测。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Peak magnitude of both link currents at the five voltage and bridge settings.](../figures/model_response.png)

五个桥路与电压工况下，两路传输电感电流的绝对峰值。
