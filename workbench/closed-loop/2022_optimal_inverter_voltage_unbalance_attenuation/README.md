# Closed-loop workbench study

An averaged three-phase bridge injects current through physical filter and grid inductors. Following the 2 s sag, the controller measures the negative sequence at the PCC and closes the current loop. Case B gives 0.14988 pu with a 500 Hz loop and 0.14978 pu at half time step against the original 0.150 ± 0.006 pu. The 250 and 1,000 Hz cases also meet that tolerance.

A1/A2 select O1 and leave about 0.00067 pu in this supplementary test. The trigger uses the paper event time. The DC rail is ideal and the current-loop bandwidth and filter are independent choices. For C the lossless analytical 0.169 pu and the reported dynamic 0.158 pu refer to different conditions. The O3 DC storage loop, the twenty-cycle review in D, and hardware waveforms remain open.

三相平均桥通过滤波电感与两条可切换的电网支路相连。2 s 跌落后，控制器从 PCC 电压测出负序并闭环调节电流。Case B 在 500 Hz 电流环下得到 0.14988 pu，半步长为 0.14978 pu，原图为 0.150 ± 0.006 pu。250 和 1000 Hz 两档也在原容差内。

A1/A2 选择 O1，稳态残余约 0.00067 pu，作为附加工况单列。跌落触发取原事件时刻，直流母线为理想电源，内环带宽及滤波器为独立设定。Case C 的 0.169 pu 无损解析值与原动态仿真的 0.158 pu 属于不同条件。O3 的直流储能控制、D 的二十周期复判及硬件波形仍待核验。

Table I, Fig. 5 and Figs. 6–10. 250 kW, 250 V line-line, 480 V DC, 60 Hz, SCR 20 to 10 and R/X=2. Rated active power before the 2 s sag. The controller samples at 24 kHz and measures the negative sequence in the third cycle before selecting O1 or O2. Unreported filter R/X modeled as 0.005/0.06 pu, baseline current-loop bandwidth 500 Hz. Post-fault measurement window 2.25–2.40 s.

[Paper](https://doi.org/10.1109/tste.2022.3163074) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
