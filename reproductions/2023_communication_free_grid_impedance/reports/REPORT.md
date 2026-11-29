# Reconstructing the shared feeder of inverters 1 and 2

Table I and Fig. 6(a–b), accepted PDF p. 7; Fig. 7(a). Inverter 2 connects through feeder 2 to the terminal of inverter 1. Feeder 1 carries both currents to the common bus. With three 5 kW inverters, the original line impedances and a 230 V RMS source, the calculated inverter-1 phase peak is 330.040 V versus 330.5 ± 0.7 V. Halving the grid impedance at 6 s and then feeder 1 at 9 s gives 328.847 and 327.671 V versus 329.2 and 327.95 V. The two additional checkpoints use the same ±0.7 V criterion.

![The common feeder carries current from two inverters. The initial voltage and both impedance-change plateaux lie inside the unchanged 0.7 V band.](../figures/diagnostic.png)

The common feeder carries current from two inverters. The initial voltage and both impedance-change plateaux lie inside the unchanged 0.7 V band.

The solver first assembles the impedance matrix from the branch-path incidence. A second calculation sums the three injected currents through each branch and solves the complex voltage equations directly. Changing only the route matrix restores the earlier three-spoke value of 328.876 V. The post-event values are settled power flows, not switching-time samples.

The independent model resolves steady positive-sequence operating points, including the paper’s one archived numerical comparison. Positive-sequence estimator transients, perturbation timing, switching waveforms and hardware performance still need separate evidence.

## 中文结果

原稿 PDF 第 7 页图 6(a–b)、表 I 及图 7(a) 给出了接线和工况。变流器 2 先经过馈线 2 接入变流器 1 端，两台电流再一起经过馈线 1 到公共母线。使用三台各 5 kW、相电压 230 V 有效值和原线路参数，变流器 1 初始峰值从旧独立支路模型的 328.876 V 修正为 330.040 V，符合原判据 330.5 ±0.7 V。6 s 网阻减半、9 s 馈线 1 阻抗再减半后得到 328.847、327.671 V，对应原文 329.2、327.95 V，新增两项也按同一容差通过。

按原图把两台变流器的电流都计入共用馈线，起始电压及两次线路切换后的平台均落在原 0.7 V 容差内。

核验范围是正序稳态工作点，含这篇唯一已登记的数值对照。正序估计器瞬态、扰动时序、开关波形及硬件性能仍需不同层次的证据。

[Communication-Free Equivalent Grid Impedance Estimation Technique for Multi-Inverter Systems](https://doi.org/10.1109/TIE.2022.3159921)
