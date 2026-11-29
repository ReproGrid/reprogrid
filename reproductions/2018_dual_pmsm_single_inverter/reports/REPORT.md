# Dual-motor current sharing at three load plateaux

Accepted PDF pp. 3–4 and 6–7, Eqs. (5), (6), (8), Table I and Fig. 11(a). The three labeled half/full-speed plateaux are 81.39%, 76.77% and 75.28%. Using separate plotted d- and q-current traces gives 81.93%, 77.38% and 75.83%, all within the 2 percentage points set before reading current ordinates. These are same-figure consistency checks. Independent nominal motor calculations with one motor at 4.4 N m and its partner free of load predict 67.61%, 68.14% and 68.14%, outside that band. Two independent steady-state formulations agree on these predictions.

![The teal markers use measured current-plot readouts from Fig. 11(a). The orange diamonds use Table I, rated torque on one motor and zero torque on the other. The heat map shows why current flowing in the lightly loaded motor affects the inferred ratio.](../figures/diagnostic.png)

The teal markers use measured current-plot readouts from Fig. 11(a). The orange diamonds use Table I, rated torque on one motor and zero torque on the other. The heat map shows why current flowing in the lightly loaded motor affects the inferred ratio.

A mean of instantaneous ratios differs from a ratio of current medians. The raw sampled currents, actual per-motor torque and drag, and the exact Fig. 6 optimization grid remain unavailable. The earlier full-grid 33.60% loss versus the Fig. 6 estimate of 7 ± 1 percentage points remains outside tolerance. No closed-loop hardware result is inferred.

## 中文结果

原稿 PDF 第 3–4、6–7 页的式 (5)、(6)、(8)、表 I 和图 11(a) 分别提供分配算法、电机参数与实验平台。半速 B 机带载、全速 B 机带载及全速 A 机带载的图注分别为 81.39%、76.77%、75.28%。从另两行 dq 电流图读取平台中位数后回算 81.93%、77.38%、75.83%，均落在读电流前预设的 ±2 个百分点内。这三项是同图自洽检查。单机 4.4 N·m、另一机零转矩的独立模型则给出 67.61%、68.14%、68.14%，三项均超差，两种稳态计算方法给出相同预测。

绿色点由图 11(a) 的 dq 电流读数回算，橙色菱形为表 I 参数下单机额定负载、另一机零转矩的预测。右图给出轻载电机电流对两机转矩电流比的影响。

瞬时比值的均值与电流中位数计算的比值有口径差异。实际各电机转矩、拖曳损耗、原始同步采样及图 6 的精确优化网格仍缺。此前全域最大损失 33.60%，超出图 6 读数 7% ±1 个百分点，这个差异仍保留，闭环台架动态尚未验证。

[Simplified Optimum Control Method for Monoinverter Dual Parallel PMSM Drive](https://doi.org/10.1109/TIE.2017.2758751)
