# Operating Region Extension of a Modular Multilevel Converter Using Model Predictive Control: A Single Phase Analysis

[Paper](https://doi.org/10.1109/tpwrd.2019.2908695)

Independent numerical study of Upper arm current (kA), Upper stack voltage (kV). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖单相 MMC 运行域的等效桥臂。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| TableI_arm_energy | Table I and Eq. (21) | 8.87 | 8.8762653 | 0.02 | published model, equation, switching state or table-derived check |
| TableII_cell_energy | Table II | 15.07 | 15.07006 | 0.02 | published model, equation, switching state or table-derived check |
| TableI_voltage_ratio | Table I | 1.1 | 1.1081524 | 0.015 | published model, equation, switching state or table-derived check |
| TableI_stack_limit | Table I | 1.18 | 1.18389 | 0.01 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the published per-arm equivalent of the 589 series capacitors. The physical inductor and resistance of each arm are separate. 335 kV is RMS because its peak reproduces the stated DC-to-AC ratio.
- Solve the physical loop at 50 Hz as in the 20 ms traces of Fig. 4. AC circulating harmonics are zero in this reproducible conventional baseline. The numerical arm insertion uses measured equivalent capacitor voltage with the published bounds.
- Use charge and physical loop equations at their original power levels. The horizon optimization and prescribed internal PLL/current-controller settings are outside the particular Fig. 1 bench.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (12003 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

5 µs 步长的纹波超差作为数值敏感性保留。这里覆盖传统稳态边界和 Eq. (4)、(21)，原文实时 MPC 运行域的增量待单独重建。 另一路工作台记录中，模型间比较有 3 项超差，步长比较有 1 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 3 model-reference and 1 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Numerical model output for mmc operating range. Upper arm current (kA); Upper stack voltage (kV) against Time (ms).](../figures/model_response.png)

单相 MMC 运行域的等效桥臂的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
