# Adaptive Modular Multilevel Converter Model for Electromagnetic Transient Simulations

[Paper](https://doi.org/10.1109/tpwrd.2020.2993502)

Independent numerical study of Arm current (A), Mean FB capacitor voltage (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖MMC 双保真模型切换。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| AEM_negative_nhb | Eq. (15), PDF p.4 | 0 | 0 | 0 | published model, equation, switching state or table-derived check |
| AEM_negative_nfb | Eq. (16), PDF p.4 | -128 | -128 | 0 | imposed condition, tracking or synthetic recovery |
| AEM_to_DEM_mean_v_difference_V | Section III-C, PDF p.6 | 0 | 2.2737368e-13 | 1e-07 | published model, equation, switching state or table-derived check |
| cap_avm_over_Ceq | Eq. (1), PDF p.3 | 4 | 4 | 1e-09 | published model, equation, switching state or table-derived check |
| block_hybrid_current_states | Fig. 5, PDF p.4 | 3 | 3 | 0 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Reproduce arm-level model transitions and Pseudo-CBA. Use the Table I 80/320 case and Fig. 10 200/200 condition as different runs.
- The arm-side external circuit is the published arm inductance and a prescribed station voltage at its terminals. Complete Fig. 9 interstation cable and all closed-loop EMTP control states are unavailable in the small benchmark.
- When a group is de-aggregated, its identical cell voltages come from its AEM state. Different switching histories cause measured variance and energy differences after detailed balancing.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 6 saved arrays (48006 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

完整图 9 站间电缆、AVM 和控制器事件不在当前范围。200/200 采用自定义投入压力测试，出现超出正常电容电压范围的轨迹。旧独立程序按组选择 DEM 且没有 AEM 一拍延迟，逐时域对照 10 项超差，另存减半步长数据。 另一路工作台记录中，模型间比较有 10 项超差，步长比较有 0 项超差。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

A separate workbench model had 10 model-reference and 0 step-refinement differences. Its internal numerical checks are separate from the source comparisons above.

## Figure

![Numerical model output for mmc adaptive. Arm current (A); Mean FB capacitor voltage (V) against Time (ms).](../figures/model_response.png)

MMC 双保真模型切换的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
