# Modulation and Capacitor Voltage Balancing Control of Multilevel NPC Dual Active Bridge DC–DC Converters

[Paper](https://doi.org/10.1109/tie.2019.2910035)

Independent numerical study of Bridge AC voltage (V), Link current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖多电平 NPC DAB 的阶梯电压与稳态电流。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| fig9 | Fig. 9(a) and Table II | [3.9979347, 160, 213.33333] | [3.9828703, 159.66321, 212.43679] | [0.55, 2, 3] | mixed vector: plotted current, imposed terminal voltage and load power balance |
| fig10 | Fig. 10(a) and Table II | [1.950204, 200, 147.60148] | [1.9464775, 200.01514, 147.62385] | [0.55, 2, 3] | mixed vector: plotted current, imposed terminal voltage and load power balance |
| fig11_i | Fig. 11(I)(a) and Table II | [0.75370547, 100, 65.832785] | [0.7411875, 99.977953, 65.803761] | [0.55, 2, 3] | mixed vector: plotted current, imposed terminal voltage and load power balance |
| fig11_ii | Fig. 11(II)(a) and Table II | [1.4305643, 120, 84.556665] | [1.4414566, 119.94018, 84.4724] | [0.55, 2, 3] | mixed vector: plotted current, imposed terminal voltage and load power balance |
| fig11_iii | Fig. 11(III)(a) and Table II | [4.2340641, 120, 311.01512] | [4.3222964, 119.89603, 310.47658] | [0.55, 2, 3] | mixed vector: plotted current, imposed terminal voltage and load power balance |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Fig. 2 simulation topology uses switchable taps on each actual split capacitor string. Fig. 7 die-level paths belong to the experimental implementation.
- All balance-controller angles are their frozen Fig. 9–11 steady values. Measured voltages initialize the original split capacitors while the actual Table II load remains connected. Results cover the first switching period; capacitor balancing loop convergence is a separate transient check.
- The initial rough manual-reading protocol and run are archived. A vector-path extraction corrected the current amplitude reading before native testing, with the original tolerances and circuit inputs preserved. Capacitor voltage perturbations are documented independently. Semiconductor conduction is ideal except 10 µΩ native on-resistance. Original primary source resistance stays at 10 mΩ.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 5 saved arrays (3525 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

矢量图读数纠正了初期人工估读的电流幅值，容差保持预先冻结的数值。本包核对平衡初值下的首个开关周期，并含初始电容偏置敏感性；原平衡控制器的收敛过程尚待核验。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for ml dab balance. Bridge AC voltage (V); Link current (A) against Time (ms).](../figures/model_response.png)

多电平 NPC DAB 的阶梯电压与稳态电流的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
