# Closed-loop workbench study

The five-bus three-phase feeder follows Fig. 10 and Tables II–III. Measured inverter currents are scaled back into the EMT network. At the 0.8 pu operating point the continuous return gives 1.325 Ω port reactance, consistent with an independent line test. A 0.5 s voltage hold gives alternating reactive power, while 50 µs exchange settles. Table IV prints 7681 and 7614 V at bus 4B. Their 67 V difference gives 0.8723% of the full-model voltage, outside the printed 0.055 ± 0.02%.

Nominal voltage as the base gives 0.9306%. The inconsistent table row does not identify the incorrect entry or invalidate the reduction method. Loads, capacitor banks and current-loop settings are independent. The full DMS, field time series, AE500 controller, amplifier output impedance and hardware captures are unavailable. The sampled-return impedance discrepancy is documented separately.

按图 10 与表 II–III 搭建五节点三相馈线，将数值逆变器实测电流按比例注回。连续电流反馈在 0.8 pu 工作点给出的端口电抗为 1.325 Ω，独立线路验证一致。0.5 s 电压保持会产生交替无功响应，50 µs 更新后收敛。表 IV 的 4 号节点 B 相两栏为 7681 和 7614 V，相差 67 V，按完整模型电压计算为 0.8723%，与刊表 0.055 ± 0.02% 不符。

用额定相电压归一化得 0.9306%。逐相表格矛盾未确定哪一栏有误，亦不能据此否定降阶方法。工况采用独立负载、并联电容和逆变器内环；完整 DMS、现场时序、AE500 控制器、放大器输出阻抗和硬件记录未取得。另列采样电流保持导致的端口阻抗偏差。

Five-bus coupled EMT feeder and a 500 kVA hardware-side numerical inverter, connected by the 12.47 kV/480 V voltage and 5 MVA/500 kVA current scales. 50 µs communication, four published Volt–VAR knees, 60 Hz. Actual phase currents close the loop.

[Paper](https://doi.org/10.1109/tie.2020.3029465) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 analyze_release.py manuscript.pdf` with PyMuPDF and your own copy of the OSTI manuscript to read the printed voltage and error columns. Numerical interface and line measurements from both integration grids are provided in comparisons.json.
