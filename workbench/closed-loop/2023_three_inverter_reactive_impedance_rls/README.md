# Closed-loop workbench study

Three single-phase averaged bridges feed a common bus through individual LCL filters and physical RL feeders. RLS estimates based on measured terminal voltages and feeder currents directly set each virtual impedance. Compensation starts at 3 s, the load doubles at 4 s, and secondary communication fails at 5 s. With a 50 µs estimator clock all three resistance and inductance estimates meet their original ±0.02 Ω and ±0.02 mH tolerances on both integration grids.

The six tests check recovery of the known Table I feeder impedances. Fig. 9 plots only inverter 1. Reactive sharing is shown as an independent waveform. The original sensing delay, estimator clock, filters and inner voltage control remain unspecified. A 1 ms RLS clock yields 1.080 Ω for feeder 1, outside tolerance. Both holding and releasing the secondary corrections after the communication failure are included.

三台单相平均桥经独立 LCL 和实际 RL 馈线并联。最小二乘辨识用馈线电流、两端实测电压，结果直接进入虚拟阻抗控制。按原文在 3 s 启用补偿、4 s 加倍负荷、5 s 切断二次通信。50 µs 辨识时钟下，三路 R 和 L 在两种积分步长均落在已登记的 ±0.02 Ω、±0.02 mH 内。

六项指标检验表 I 已知阻抗的辨识，图 9 仅绘出 1 号变换器。图 7 的无功分担作为独立波形展示，传感延迟、原估计时钟、输出滤波器和内部电压控制未给全。辨识时钟放慢到 1 ms 时，1 号线路电阻为 1.080 Ω，已超过容差。保留通信中断后维持或撤出二次校正两种实现。

Table I, Figs. 2–4 and 7–9, Eqs. (13), (15)–(18), (20)–(21). 230 V rms, 50 Hz, three 5 kW sources, RLS forgetting factor 0.995 and SOGI gain 0.35. Feeder identification is enabled for 60 ms before virtual impedance assignment. The passive load is rated 3 kW/3 kvar and doubles to 6 kW/6 kvar.

[Paper](https://doi.org/10.1109/tie.2022.3167141) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
