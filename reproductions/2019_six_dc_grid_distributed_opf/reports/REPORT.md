# A power-balance bound for six printed dispatch values

Fig. 2 and Tables I–II, accepted PDF pp. 6–7. The upstream breaker is open and all six bus voltages lie in 380–420 V. For each subtree, signed node power divided by an admissible voltage bounds its line current by Kirchhoff’s law. Summing resistance times squared minimum current bounds total loss. Rounding each printed generator by up to 0.05 W raises the available surplus to at most 9.2 W. Any feasible dispatch needs a maximum generator correction of at least 15.679 W (15.67896 W before rounding). A six-voltage power flow with 16.17444 W added to every generator provides an upper bound, with largest relative change 0.0384%.

![At the table's displayed precision, five branch-current bounds require at least 103.56 W of loss. The nominal surplus is 8.9 W. An independently solved feasible operating point is shown in orange.](../figures/diagnostic.png)

At the table's displayed precision, five branch-current bounds require at least 103.56 W of loss. The nominal surplus is 8.9 W. An independently solved feasible operating point is shown in orange.

This calculation uses the distributed generation column and the post-step constant-power loads. It bounds the size of a physical correction. It does not determine whether iteration stopping, the PSCAD interface, a load readout or another implementation detail caused the gap. Synchronized terminal voltages, injections and stopping criteria remain unavailable.

## 中文结果

原稿 PDF 第 6–7 页图 2、表 I 和表 II 对应外部断路器断开、六节点电压 380–420 V。对每棵下游子树，用节点净功率和允许电压范围约束其注入电流，再用基尔霍夫电流定律约束线路电流。各支路电阻乘电流下限平方后求和，可给出总损耗下界。每台发电机容许 ±0.05 W 的末位舍入时，可用余量最多为 9.2 W。任何可行调度对单台机组的最大修正至少约 15.679 W；六台均增加 16.17444 W 时已找到满足电压及机组上限的潮流，最大发电功率相对改变量 0.0384%。

按原表显示精度汇总五条支路，线路损耗至少为 103.56 W，六机发电合计只比负载高 8.9 W。橙色是独立求得的可行工作点。

核对对象是表 II 的分布式发电量列及阶跃后的恒功率负载。可行修正区间给出了差异的量级，尚不能判断是迭代停时、PSCAD 接口、负载读数或其他实现环节导致。定位具体来源仍需同步端电压、功率注入记录与终止判据。

[Unified Distributed Control of Stand-Alone DC Microgrids](https://doi.org/10.1109/TSG.2017.2757498)
