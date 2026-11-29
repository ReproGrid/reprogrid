# Closed-loop workbench study

With the Fig. 5 terminal-current sensor, the measured peak of the conventional impedance is 1.94284 times Rd, within the registered Fig. 13 analytic-curve band of 1.9 ±0.12. Exact and simplified shaping reduce the peak ratios to 1.019 and 1.036 in the same native test. The two Fig. 12(a) operating points give the same peak to five decimals. Only the conventional peak has a registered numerical target.

Sec. IV-A uses choke current in the laboratory. Changing only the sensor gave a 1.7442 peak ratio, outside the registered band. The conventional 1.2 kW step did not reproduce the 5.5 ±0.5 V low-preload sag: 4.396 V from zero preload at the nominal delay. Electronic-load bandwidth, original preload, exact duty-update timing and passive losses are unknown. Fig. 16 uses an unspecified third-unit controller. The physical bench and the boost experiment remain open.

按图 5 的端口电流反馈，原生电路测得传统下垂阻抗峰值为 Rd 的 1.94284 倍，落在图 13 理论曲线的登记范围 1.9±0.12。精确与简化整形分别降到 1.019 和 1.036 倍。两个独立基线负荷的峰值在小数点后五位一致。仅传统下垂峰值计入登记数值对照。

第四节 A 的实验用电感电流反馈；只换传感位置，峰值变为 1.7442 倍，超出原容差。传统下垂、零前置负荷和名义延迟的 1.2 kW 台阶下陷 4.396 V，超出低前置负荷登记带 5.5±0.5 V。缺电子负载带宽、实际先期负荷、占空比更新时间和无源损耗。图 16 的第三台参数未完整披露，实物和 Boost 实验仍待核实。

Figs. 5, 12(a), and 13; Table I. Three averaged 380 V buck legs, each with 1.6 mH and 200 µF, 12.5 kHz two-loop PI, conventional 1.33 Ω droop, exact Eq. (20) and simplified Eq. (26). Twenty-four physical 50 mA multisine components span 10 Hz to 5 kHz. The analytic diagram senses terminal current. Two independent baseline powers of 1.2 kW and 2.4 kW are tested. At each operating point the controller changes at 0.3 and 0.6 s; each frequency estimate uses 0.2 s after 0.1 s settling. A half-cycle command latency and zero-order hold realize approximately one switching period in total.

[Paper](https://doi.org/10.1109/TPEL.2019.2951729) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
