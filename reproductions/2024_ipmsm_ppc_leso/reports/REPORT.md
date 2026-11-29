# Can the 20 A current rating produce 72 N m?

Sec. II-A and Table I, accepted PDF pp. 3 and 7. At zero d-axis current the 20 A peak and phase RMS conventions produce 51.84 and 73.31 N m against 72 ± 1.5 N m. Including reluctance torque and optimizing current angle raises the available electromagnetic maxima to 53.06 and 76.60 N m. The minimum phase peak for exactly 72 N m is 26.70 A. At 157 rad/s mechanical speed, the ideal linear-SVPWM minimum bus is 587.7 V at minimum current or 509.0 V when the full 20 A RMS allowance is used.

![The 72 N m contour lies outside the 20 A peak circle. On the 20 A RMS disk, current angle changes the ideal DC-bus voltage needed at rated speed.](../figures/diagnostic.png)

The 72 N m contour lies outside the 20 A peak circle. On the 20 A RMS disk, current angle changes the ideal DC-bus voltage needed at rated speed.

The table labels the current in amperes without specifying peak or RMS. The nameplate torque basis, measured bus voltage, inverter drops, current limits and learned controller weights remain unavailable. These steady electromagnetic limits do not validate shaft torque, startup dynamics or the controller experiment.

## 中文结果

原稿 PDF 第 3、7 页的 II-A 节与表 I 给出 dq 模型和电机参数。令 d 轴电流为零，20 A 峰值和相有效值口径分别给出 51.84、73.31 N·m，对照原判据 72 ± 1.5 N·m。计入磁阻转矩并优化电流角后，可用电磁转矩上限分别为 53.06、76.60 N·m。达到 72 N·m 的最小相电流峰值为 26.70 A。在 157 rad/s 机械转速和理想线性 SVPWM 下，最小电流点需 587.7 V 母线；用足 20 A 有效值时，最低为 509.0 V。

72 N·m 等转矩线位于 20 A 峰值电流圆之外。在 20 A 有效值电流圆内，改变电流角可以降低额定转速时所需的理想母线电压。

表 I 只写电流单位 A，具体峰值或有效值口径仍待核对。铭牌转矩定义、台架母线电压、逆变器压降、限流设置及学习控制器权重均缺。这组稳态电磁可达边界不能验证轴端转矩、启动瞬态或控制器台架结果。

[Observer-Based Prescribed Performance Speed Control for PMSMs: A Data-Driven RBF Neural Network Approach](https://doi.org/10.1109/TII.2024.3357194)
