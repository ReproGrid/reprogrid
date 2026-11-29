# Closed-loop workbench study

A physical three-phase LC filter, cable and two 115-ohm banks implement the Fig. 10 islanded switch. Three active-power controllers also undergo the Fig. 8/9 250 W reference and −0.05 Hz grid events. Four of six registered RoCoF ratios pass on both grids, including both 200 ms comparisons.

The HPF 50 ms ratio is about 1.210 versus 1.367 ± 0.06. The BPF 100 ms ratio is about 1.010 versus 0.101 ± 0.06; the paper prints 1.0 rad/s², while its Fig. 10(c) trace independently reads about 9.4 rad/s². Both discrepancies are retained. Original inner PI gains, DC voltage, reactive control and hardware latency remain open.

用实接三相 LC、电缆和双 115 Ω 负荷完成图 10 投切，并在图 8/9 的 250 W 指令与 −0.05 Hz 电网阶跃下比较传统、HPF、BPF 三种功率控制器。两种步长下，六个原登记惯性比值通过四个；200 ms 的 HPF、BPF 比值均在原容差内。

HPF 的 50 ms 比值约 1.210，原值 1.367 ± 0.06。BPF 在 100 ms 的比值约 1.010，原登记为 0.101 ± 0.06；原文印为 1.0 rad/s²，但图 10(c) 曲线独立读值约 9.4 rad/s²。保留两处超差。内环 PI、直流电压、无功控制和硬件延迟均非原装置已知值。

Table III three-phase bridge, physical L-C filter and R-L cable, and measured feedback. Three original outer controls and resistor, power-command and grid-frequency steps. Independent inner-loop realization; editable primary and half-grid replay. With REBUILDIEEE_EMT_STUDIO set, run python analyze_release.py using NumPy.

[Paper](https://doi.org/10.1109/tie.2024.3481992) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
