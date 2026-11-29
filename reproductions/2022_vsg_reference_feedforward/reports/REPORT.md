# A three-cycle RoCoF measurement for the islanded VSG

Fig. 7(b), Table II, accepted PDF p. 5. The paper refers to Bugdal et al. (2006) for RoCoF calculation. That method compares frequency values three cycles apart, giving 60 ms at 50 Hz. Using displayed current-to-60-ms-earlier slopes gives approximately −7.615, −7.607 and −7.650 rad/s² on the three source curves, consistent with their labels. Under J = 70, D = 350 and a 600 W step, the independent model predicts −8.571 rad/s² instantaneously or −7.405 rad/s² over 60 ms, versus the RFF1 label of −7.68 ±0.2 rad/s². The finite-window model still falls outside tolerance.

![The paper’s Fig. 7(b) labels are compatible with three-cycle readouts of its own plotted traces. The first-order independent model misses the frozen RFF1 tolerance by 0.075 rad/s².](../figures/diagnostic.png)

The paper’s Fig. 7(b) labels are compatible with three-cycle readouts of its own plotted traces. The first-order independent model misses the frozen RFF1 tolerance by 0.075 rad/s².

The full-reference calculation uses the reproduced swing equation and verifies the result by numerical integration. The source-check uses only a few derived endpoint values in the package. On each published piecewise-linear curve the most negative moving 60 ms slope was sought near the annotated event by checking all segment knots and all knots shifted by 60 ms. The underlying waveform is not redistributed. [Bugdal et al., 2006, measurement procedure on p. 140](https://citeseerx.ist.psu.edu/document?doi=535c8cf320bce597561e27436ad215c173a744de&repid=rep1&type=pdf)

The plotted-waveform result checks the source’s readout only. Raw load-power data, the frequency estimator, sampling timestamps and inner-loop response are unavailable. Reproducing the same-figure labels does not establish agreement of the independent dynamic model.

## 中文结果

原稿 PDF 第 5 页的图 7(b)、表 II 与引用的 Bugdal 等（2006）给出了测量依据。该方法用相隔三个周期的频率求差，50 Hz 时为 60 ms。由三条原图曲线分别读得约 −7.615、−7.607、−7.650 rad/s²，均与各自标注相容。对 J = 70、D = 350、600 W 负载阶跃的独立模型，瞬时导数为 −8.571 rad/s²，三周期斜率为 −7.405 rad/s²，后者仍超出 RFF1 的 −7.68 ±0.2 rad/s² 判据。

图 7(b) 自身的三条频率曲线按三周期读数可复得图注；独立一阶模型按同样口径计算，仍比 RFF1 原容差边界多偏 0.075 rad/s²。

图线互核只确认原图读数。尚缺原始负载功率、频率测量器、采样时间戳以及内环响应，独立动态模型的原对照项仍未通过。

[A Reference-Feedforward-Based Damping Method for Virtual Synchronous Generator Control](https://doi.org/10.1109/TPEL.2022.3152358)
