# Closed-loop workbench study

The three-phase R–L line and measured-power droop circuits replay Appendix B. Native current decay gives 31.831 ms against the original 30 ms approximation and registered ±3 ms. Additional runs check the 0.5–2 Hz power coefficient and stability with the 5 Hz filter.

At the declared operating point the author manuscript’s Eq. (44) gives +0.004458 pu·s/rad. Eq. (38) and native measurements give −0.004458, outside the registered ±0.0001. The droop boundary applies to the stated fixed-magnitude circuit. The Fig. 10 operating point, inner loops, mixed devices and version-of-record equation remain open.

附录 B 的三相 R–L 线路与实测功率下垂闭环已复跑。原文线路时标约 30 ms，原容差 ±3 ms，工作台自由衰减测到 31.831 ms。另核对 0.5–2 Hz 的低频功率系数和 5 Hz 滤波下的稳定性。

按公开作者稿式 (44) 求得的低频导数系数为 +0.004458 pu·s/rad，式 (38) 独立推导和实测为 −0.004458，超出原 ±0.0001。临界下垂只适用于声明的两端定幅模型。原 Fig. 10 的运行点、内环和混合设备尚待核验，正式排版版本的公式待查。

Appendix B, equal nominal terminal voltages, 50 Hz, X/R = 10, X = 0.14 pu, Table I 5 Hz power filter and nominal 2% droop. The line reactance magnitude and voltage scale are declared settings. Run python3 analyze_release.py for the exact rational coefficient and Routh calculation.

[Paper](https://doi.org/10.1109/TPWRS.2021.3061434) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
