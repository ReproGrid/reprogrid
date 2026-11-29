# Closed-loop workbench study

A three-phase switched converter closes the power loop on measured voltages and currents. The 5 to 10 A active-current step gives 4.9997 and 9.9994 A. Active power is 1,166.7 and 2,333.3 W against the Fig. 3 plateaus of 1,200 and 2,400 W, within ±110 W. Reactive current and power also meet the original limits.

The original tracking PI gains are unavailable. This implementation uses a 200 Hz bandwidth and shifts the event time origin. Bench sampling, switching losses and pointwise settling behavior remain open.

三相两电平变换器用实测电压和电流闭环控制功率。图 3 的有功电流从 5 A 切到 10 A，复跑得到 4.9997 和 9.9994 A。有功平台为 1166.7 和 2333.3 W，对应原图 1200 和 2400 W，在 ±110 W 内。同期无功电流和无功功率也在原容差内。

原文未给定跟踪 PI 增益，独立实现采用 200 Hz 带宽，平移事件时间以缩短仿真。原台架采样、开关损耗及瞬态调节时间均未取得逐点对照。

Table I and Fig. 3, 730 V DC, 110 V rms grid, 50 Hz, 5 mH/0.15 Ω filter, 10 kHz PWM, 5 to 10 A at 0.1 s. Source tolerances ±0.45 A and ±110 W/var.

[Paper](https://doi.org/10.1109/tpel.2018.2883507) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
