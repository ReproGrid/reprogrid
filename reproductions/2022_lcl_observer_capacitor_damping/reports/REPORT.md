# One inductance interval for two antiresonance ratios

Table II, accepted PDF p. 8 (printed p. 7), gives 1.4 mH for both inductors, 9.8/24.8 µF and a 10 kHz sampling rate. The ratios referred to fs/6 are 0.81526 and 0.51249 against 0.85 and 0.50, each with the original ±0.025 criterion. Transfer-function zeros cross-check both values. At fixed nominal capacitances, a common effective inductance in [1.3341, 1.3671] mH fits both bands. This interval measures sensitivity.

![The shaded overlap shows the common inductance change that satisfies both original ratio tolerances with their nominal capacitors. The right panel also varies capacitance.](../figures/diagnostic.png)

The shaded overlap shows the common inductance change that satisfies both original ratio tolerances with their nominal capacitors. The right panel also varies capacitance.

The shared fitted range does not identify the inductor used on the bench. Measured L and C, digital PR coefficients and port-admittance traces are needed to distinguish component deviations from a rounded case label and to reproduce the passivity experiment.

## 中文结果

原稿 PDF 第 8 页（印刷页 7）表 II 的两侧电感均为 1.4 mH，电容为 9.8、24.8 µF，采样率 10 kHz。以 fs/6 为基准的复算比值为 0.81526、0.51249，对应原文 0.85、0.50，原容差均为 ±0.025。状态空间传函零点交叉核对了两项数值。若电容固定，等效电感为 1.3341–1.3671 mH 时两组均能进入容差带。

左图阴影是固定两组电容时可同时满足原始容差的电感变化区间；右图同时扫描电感和电容，颜色表示两组中较大的归一化偏差。

共用的可行电感区间是敏感性结果。还需实测 L、C、离散 PR 系数和端口导纳轨迹，才能区分元件偏差与工况标题取整，并核验实验无源性。

[Passivity-Oriented Design of LCL-Type Grid-Connected Inverters With Luenberger Observer-Based Active Damping](https://doi.org/10.1109/TPEL.2021.3109434)
