# Which voltage base explains the feeder validation table?

Section II and Table IV, accepted PDF pp. 3 and 8. The reported 12.47 kV line-to-line rating gives a 7199.56 V phase base. With this base, 14 of 15 percentage errors round to the printed digits. The 7681 V and 7614 V entries at Bus 4b differ by 67 V, yielding 0.93061% on the nominal base or 0.87228% on the full-model value. Both miss 0.055% ±0.02 percentage points. The printed percentage implies about 3.96 V on the nominal base.

![A nominal phase-voltage base reproduces 14 of 15 printed errors to their displayed precision. Only Bus 4 phase b lies outside even after accounting for the whole-volt input rounding.](../figures/diagnostic.png)

A nominal phase-voltage base reproduces 14 of 15 printed errors to their displayed precision. Only Bus 4 phase b lies outside even after accounting for the whole-volt input rounding.

For each cell the executable compares the absolute difference of the two tabulated voltages against both the full-model and nominal-base definitions. Each voltage rounded to the nearest volt allows ±0.5 V; therefore the difference can shift by at most 1 V. The percentage column is printed at a 0.001 percentage-point resolution.

An underlying unrounded bus voltage or corrected table entry is needed to identify which displayed quantity accounts for the discrepancy. The table check alone cannot validate PHIL dynamics, field loading or hardware timing.

## 中文结果

原稿 PDF 第 3、8 页给出 12.47 kV 线电压额定值及表 IV 逐相对照。换算得到相电压基值 7199.56 V；以该基值计算，15 个误差值中 14 个舍入后逐项吻合。4 号节点 b 相的 7681 V 与 7614 V 相差 67 V，按额定基值为 0.93061%，按完整模型电压归一化为 0.87228%。两者均超出原判据 0.055% ±0.02 个百分点。原误差栏若按额定基值反推则只相差约 3.96 V。

以标称相电压为基值，15 个误差打印值中 14 个可复得至末位。即使两列电压都允许按整数伏显示，只有 4 号节点 b 相仍无法解释。

缺少未舍入的节点电压或经确认的表格读数，尚不能确定三项打印量中哪一项带来差异。该表格核对也不涵盖 PHIL 动态、现场负载与硬件时序。

[Improving the Performance of Integrated Power-Hardware-in-the-Loop and Quasi-Static Time-Series Simulations](https://doi.org/10.1109/TIE.2020.3029465)
