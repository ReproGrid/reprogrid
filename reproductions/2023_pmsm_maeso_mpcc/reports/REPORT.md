# 第十二篇资料核对 · PMSM 模型辅助扩张状态观测器

IEEE TPEL 10.1109/TPEL.2022.3225626。已从 University of L’Aquila 仓储取得出版版。表 I–IV 给出电机参数、100 μs 单采样、预测时域 2、控制时域 1、电压六边形、电流八边形、5 A 约束，以及 C1–C3 参数失配。图 5–6 的仿真在 0.05 s 将速度参考从 −1000 改为 +1000 r/min。

式 (27)–(28) 用观测器带宽计算增益，查阅的正文和参数表未给实际带宽。速度反转还依赖电机惯量、阻尼、速度 PI 和比较控制器整定，公开稿没有给出复跑所需的整套数值。时域原始数据与 RMS 统计窗口也待取得。

**原速度反转与带宽对照暂缓。** 已按这些参数重建固定转速的观测器误差极点和名义模型的两步电流优化。原图的 RMS 误差或实测带宽仍需相应的整定、波形或模型文件。

[期刊 DOI](https://doi.org/10.1109/TPEL.2022.3225626) · [机构全文存档](https://hdl.handle.net/11697/212481) · [来源清单](../sources/source_manifest.json)

## 已独立复跑的子模型

观测器使用 100 µs 前向欧拉离散化、恒定扰动和冻结转速。原文三组电阻、电感倍数代入模型和增益。式 (27) 的稳定带宽上界均为 20,000 rad/s；式 (28) 的 C1、C2、C3 上界分别约为 16,094、18,253、13,824 rad/s。边界上的极点模等于 1。在五档转速、每组七个带宽点，以矩阵特征多项式和特征值交叉核验解析计算。

48 V 直流母线、5 A 约束和零前一步电压下，用多边形枚举与独立 SLSQP 求解同一个两步优化问题。135 个工况中 44 个至少触及一个约束；两求解器的最大电压偏差为 1.85 µV。热图每一格代表一个真实求解工况，首行初始电流为零，其余各行幅值为 4.25 A。上下两幅采用不同研究工况，未将两套模型接成闭环。

## Scope in English

A frozen-speed homogeneous observer model gives the forward-Euler stability limits for the full and simplified gains. Separately, 135 nominal two-step current optimizations compare active-set enumeration with SLSQP under voltage and current polygon limits. Forty-four optima reach a constraint. These are internal analytical and numerical checks. Experimental speed reversal and measured current-loop bandwidth require controller tuning, mechanical parameters, synchronized traces and the original measurement window.
