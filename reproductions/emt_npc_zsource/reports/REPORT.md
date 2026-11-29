# Novel Space Vector Pulsewidth Modulation Strategies for Single-Phase Three-Level NPC Impedance-Source Inverters

[Paper](https://doi.org/10.1109/tpel.2018.2859194)

Independent numerical study of Split capacitor (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖准 Z 源 NPC 冗余半电平的电荷路径。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| upper_path | Fig. 4(a)–(b) | [0.28097172, 4.0619746] | [0.28097155, 4.0619744] | 0.05 | published model, equation, switching state or table-derived check |
| lower_path | Fig. 4(a)–(b) | [4.0619746, 0.28097172] | [4.0619744, 0.28097155] | 0.05 | published model, equation, switching state or table-derived check |
| balanced_vector_average | Sec. III below Fig. 4 | 0 | 0 | 1e-12 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The input 240 V, all four 240 µH inductors and output filter are from the experiment table. For a short non-shoot-through fixture use the Fig. 8 design example Ds=0.2 to initialize a nominal 400 V ideal link. This fixture checks redundant paths directly; it does not assume the example is the unique Fig. 11 laboratory duty.
- Load resistance is derived from printed output rating. Current initial conditions come from the +Vdc/2 vector and load rating, with a separate slope and initial current sensitivity. Paths run separately while preserving front-end cap dynamics.
- The claim being tested is equal charge utilization. The full 12-sector shoot-through control and measured end-to-end THD need a different experiment.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 2 saved arrays (802 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

用 Fig. 8 的示例初始化，选用只覆盖正向导通的有源开关模型。12 扇区直通、电流 THD 和源实验控制器不在范围。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for npc zsource. Split capacitor (V) against Time (ms).](../figures/model_response.png)

准 Z 源 NPC 冗余半电平的电荷路径的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
