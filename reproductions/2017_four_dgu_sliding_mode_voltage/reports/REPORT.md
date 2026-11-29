# Before-switch currents and PI integral initialization in the four-DGU ring

Tables I–III and Fig. 3(a), accepted PDF pp. 6–7. Under the original gains and switches at 40 and 60 ms, eight cases with the outer voltage PI integral initialized to zero yield 162.177–162.308 V in the 73–88 ms window, within 162.216 ±0.3 V. Eight equilibrium-preloaded cases yield 162.628–162.758 V and miss the same band. Earlier four-bus voltage readouts at 3–35 ms have root-mean-square errors of 0.10–0.70 V for zero outer integral versus 3.57–4.26 V for preloading. These earlier values were kept separate from the post-switch comparison.

![The colored envelopes cover eight electrical initializations for each outer integrator state. The separate 73–88 ms test shows which combinations enter the frozen voltage band.](../figures/diagnostic.png)

The colored envelopes cover eight electrical initializations for each outer integrator state. The separate 73–88 ms test shows which combinations enter the frozen voltage band.

The model propagates the printed dq network with an exact zero-order hold at 5 µs. For each of 16 combinations it toggles initial electrical currents, outer voltage and inner current integrators, and selects either full nominal or 98% capacitor voltage. The plot and both frozen PI test windows use the original 0.5 ms output decimation. A direct sequence of 100 updates cross-checks each block propagation. The four earlier SSOSM checkpoints are preserved in the frozen inputs and are outside the new executable’s scope.

The exact electrical and controller initial states are undisclosed. The pre-switch data distinguish two initialization families and do not identify a unique case. The archived discrepancy and the SSOSM implementation gaps remain open; the new calculation covers the nested PI voltage loop.

## 中文结果

原稿 PDF 第 6–7 页表 I–III、图 3(a) 给出环网参数与 40、60 ms 的两次切换。保留增益和原判据，外电压 PI 积分从零启动的 8 个工况在 73–88 ms 得到 162.177–162.308 V，均进入 162.216 ±0.3 V。平衡点预充的 8 个工况给出 162.628–162.758 V，均超差。另取切换前 3–35 ms 的四台电压读数，清零组均方根误差 0.10–0.70 V，预充组为 3.57–4.26 V。

两种颜色分别表示外电压积分清零与平衡点预充；每组覆盖八种电气和内环初态。右图用独立的 73–88 ms 窗核对，不同初态家族出现清楚分离。

原文未披露电路与控制器的确切初态，切换前证据能区分两个初态家族，尚不能锁定唯一实现。此前超差及 SSOSM 实现缺口均保留，本次计算覆盖串级 PI 电压环。

[Decentralized Sliding Mode Control of Islanded AC Microgrids With Arbitrary Topology](https://doi.org/10.1109/TIE.2017.2694346)
