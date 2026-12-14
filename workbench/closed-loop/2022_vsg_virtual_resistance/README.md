# Closed-loop workbench study

The VSG loop couples a three-phase R–L grid and average bridge to measured PCC power. Fig. 10 cases 1 and 4 give first-swing angles of 1.601 and 1.460 rad and peak speed deviations of 1.892 and 1.763 rad/s, all inside the registered source tolerances. In the held 0.40 pu sag of Fig. 15, the 20 W/V case slips after about 1.431 s while the 50 W/V case stays synchronized.

In Fig. 10, case 2 slip time exceeds the internal refinement tolerance and case 3 changes class between solver grids. Case 5 gives 0.917 rad and 0.983 rad/s against 1.200 rad and 1.570 rad/s in the source. The effective gain and filtering, Fig. 11 stability boundary, Fig. 15 fault clearance, and bench waveforms remain open.

三相 R–L 电网、平均桥与实测 PCC 功率组成 VSG 闭环。图 10 工况 1 和 4 的首摆功角为 1.601、1.460 rad，峰值频偏为 1.892、1.763 rad/s，均在原容差内。图 15 的 0.40 pu 持续跌落中，20 W/V 约 1.431 s 后失步，50 W/V 保持同步。

图 10 工况 2 的滑移时间未通过内部步长容差，工况 3 的分类随步长改变。工况 5 首摆为 0.917 rad、0.983 rad/s，原文为 1.200 rad、1.570 rad/s。尚缺原有效增益及滤波设定、图 11 原稳定边界、图 15 故障清除工况和台架录波。

Balanced 1 to 0.60 or 0.40 pu grid step at 0.20 s, with a 10 s held sag. Table I supplies the 12 mH, 22.5 mΩ physical line, 2 kW and 100 V phase peak. The virtual drop is calculated from measured phase currents; measured physical PCC power feeds the swing equation and Q–V droop. Average bridges use split ±190 V rails for headroom. The 2 μs and 1 μs solver grids retain the same 4 μs simulation controller clock. Original vector readback tolerances are ±0.03 rad and ±0.15 rad/s. Run `python3 analyze_release.py protocol.json --independent-only` with NumPy and SciPy to repeat the continuous rotating-frame R–L calculation.

[Paper](https://doi.org/10.1109/TIE.2021.3082055) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
