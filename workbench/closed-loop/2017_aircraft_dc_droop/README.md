# Closed-loop workbench study

Closing the current loop around the physical 9.7 Ω resistor adds R/L to the linear coefficient of the normalized characteristic polynomial. For gains from Eq. (12), Eq. (11) predicts a complex pair while the loaded circuit has two real poles. A 0.2 A step distinguishes the responses; resistor-voltage feedforward recovers the displayed response. Two active rectifiers and the buck are also replayed over the nine-second Fig. 14 sequence and in switched device tests.

The proof tests pole placement in the displayed load-current loop. With the 270 V reference and 9.7 Ω resistor, 0 of five Figure 14 plateaus meet the ±1.5 V band. The 7 kW command reaches unit duty and about 6.777 kW at the resistor. A reference near 268 V narrows voltage errors; load resistance and additional consumption affect the final plateau. Bench gains, capacitances, protection and delivered-power records remain unavailable.

按图 4、5 将 9.7 Ω 电阻接回电流环，特征多项式的一次项增加 R/L。按式 (12) 设计的一组增益，式 (11) 预测共轭极点，实际负载电路却有两个负实极点。0.2 A 指令阶跃可区分两种响应；加入电阻电压前馈后可恢复所印响应。另在工作台搭出两台三相有源整流器与降压负载，按图 14 运行 9 秒，并用器件开关模型复核各功率平台。

反例针对所印负载电流环的极点配置。按 270 V 参考值和 9.7 Ω 原工况，图 14 五个平台按 ±1.5 V 容差通过 0 项；7 kW 指令下占空比已到 1，电阻实收约 6.777 kW。约 268 V 的参考值能缩小电压偏差，负载电阻或附加载荷也影响末档。原台架增益、电容、保护及功率测量记录仍缺。

Oxford accepted manuscript Figs. 4, 5, 10 and 14; Table II buck load and source filters. Two 200 Hz rectifier supplies and 12 kHz device cases. Exact load-loop pole check and nine-second 3–7 kW command sequence.

[Paper](https://doi.org/10.1109/tie.2017.2711552) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 load_terminal.py` for the two rational pole calculations. Use `python3 analyze_release.py` with NumPy and SciPy to compare load responses. See [derivation and operating conditions](THEOREM.md).
