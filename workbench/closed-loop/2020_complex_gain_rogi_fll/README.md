# Closed-loop workbench study

Measured three-phase terminal voltages drive the paper’s ROGI frequency-locked loop. Its angle also controls an independent grid-following converter. When the balanced voltage halves, the complex gain gives a 1.733 Hz frequency excursion and 5.738° terminal phase error. Both integration grids meet the Table I comparisons of 1.74 ± 0.04 Hz and 5.8 ± 0.15°. The amplitude enters the specified 5% band in 16.4 ms.

The source tests a synchronizer. The 700 V averaged bridge, 3 A command, filter and feeder are an independent application. The phase comparison uses simultaneous terminal voltage. Comparing to the programmed source clock instead gives a 5.648° peak at 5 µs sampling. Clock, imaginary-gain and finite-feeder sensitivities are included. The authors’ discrete implementation and original time records are unavailable.

实测三相端电压进入论文的 ROGI 频率锁定环，再用估计角控制独立并网桥的三相电流。平衡电压跌至 0.5 pu 时，复增益产生 1.733 Hz 的频偏和 5.738° 的端电压相角误差，两种积分步长均满足表 I 的 1.74 ± 0.04 Hz 和 5.8 ± 0.15°。电压幅值进入原 5% 误差带用时 16.4 ms。

原文检验同步器。700 V 平均桥、3 A 电流指令、电感和阻性馈线用于检验控制接口。相角对照以同一时刻实测端电压为基准；若改与编程电源指令相比，5 µs 采样算例的峰值为 5.648°。附 2.5、5、10 µs 时钟、其余虚增益和有限馈线阻抗的敏感性。尚缺作者离散实现与原始时序文件。

Figs. 1–2, Fig. 5 and Table I. Initially locked at 50 Hz and 1 pu. At 20 ms, test 1 halves the balanced voltage and test 2 makes a phase-continuous 2 Hz frequency step. k=160, λ=12791, k′=−64 (complex) or 0 (real).

[Paper](https://doi.org/10.1109/tie.2019.2903748) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
