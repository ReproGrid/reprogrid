# Two stability boundaries in the two-bus example

Fig. 6 and Eqs. (26)–(30), accepted PDF p. 7. The figure’s 7.59 rad/s is a decentralized phase criterion at α = 0.871. Evaluating the load and line phases at that gain gives 7.58797 rad/s, inside the original ±0.1 rad/s band. The centralized and certificate gains are 20.77449 and 18.08366; their ratio is 0.870474. All four registered comparisons pass their original tolerances. The earlier 7.82642 rad/s is the centralized eigenfrequency at α = 1.

![At full gain the network eigenvalue crosses the imaginary axis at 7.8264 rad/s. At the lower gain in Fig. 6 the component certificate reaches phase opposition at 7.5880 rad/s.](../figures/diagnostic.png)

At full gain the network eigenvalue crosses the imaginary axis at 7.8264 rad/s. At the lower gain in Fig. 6 the component certificate reaches phase opposition at 7.5880 rad/s.

The centralized limit is obtained from the zero real part of the cubic’s dominant root and cross-checked against Routh–Hurwitz. The certificate endpoint is the zero of the load impedance. For the rounded α used in the figure, a bracketed root isolates the vanishing imaginary part of the rotated impedance and checks that its real part is negative. Replacing the independently computed centralized gain by the rounded printed 20.77 gives 7.58761 rad/s.

The source gives no separate source and line resistances for this example. The centralized model retains the previously declared total R = 1 assumption. These four checks cover the analytical two-bus example; the real-time hardware and other converter cases require separate validation.

## 中文结果

原稿 PDF 第 7 页图 6 与式 (26)–(30) 对应两种边界。图中的 7.59 rad/s 是 α = 0.871 时的分散式相位判据；按该工况复算为 7.58797 rad/s，进入原 ±0.1 rad/s 容差。集中式与证书临界增益分别为 20.77449、18.08366，其比值为 0.870474。四个已登记的对照项均按原容差通过。此前的 7.82642 rad/s 对应 α = 1 的集中式特征根。

在全增益下，网络特征根在 7.8264 rad/s 穿过虚轴。图 6 使用较低增益，相位证书在 7.5880 rad/s 出现方向相反的边界。

原文没有分别给出电源与线路电阻，集中式算例沿用总电阻系数 R = 1 的显式假设。四项通过仅覆盖两节点解析算例，实时硬件与其他变流器工况仍需独立验证。

[Network Topology Invariant Stability Certificates for DC Microgrids With Arbitrary Load Dynamics](https://doi.org/10.1109/TPWRS.2021.3110803)
