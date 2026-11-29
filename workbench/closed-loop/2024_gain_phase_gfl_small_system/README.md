# Closed-loop workbench study

Example 2 closes the original LCL, average bridge, PQ loops, current loop and PLL. The 0.20 and 0.25 pu finite reactor steps decay. Interpreting the pre-event 1.0135 pu source-plot voltage as the filter voltage puts the small-disturbance boundary near 0.292 and 0.293 pu on the two grids, within the registered 0.295 ± 0.005 pu.

A 1-pu remote emf yields a boundary near 0.286 pu, outside tolerance. Neither operating-point assumption sustains the published near-constant oscillation after the 0.1→0.295 pu event. Four terminal excitations give a sufficient network gain of 4.658 and 4.652 versus the registered 4 ± 0.15. Exact PLL tuning, voltage measurement location and Q reference remain open. A method failure has not been established.

例 2 的三相 LCL、平均桥、P/Q 外环、电流环和 PLL 完成原图 17 的三次电抗切换，0.20、0.25 pu 两档均衰减。将原图事件前 1.0135 pu 读作滤波端电压时，两步长的小扰动临界值约为 0.292、0.293 pu，落入原登记 0.295 ± 0.005 pu。

设远端电压为 1 pu 时，两步长的小扰动临界值约 0.286 pu，超出容差。0.1→0.295 pu 大事件在两种工作点下都未保持原图近等幅振荡。四个三相端口实验给出的网强充分界为 4.658 和 4.652，超出原 4 ± 0.15；PLL 带宽口径、无功设定和电压测点仍未明确，尚无方法失效证据。

Example 2. Original 50-Hz three-phase LCL and averaged bridge with measured-current feedback, PQ controllers and PLL. Each 0.5-s reactor change has two integration-grid runs. To recompute the decision metrics run python analyze_release.py with NumPy and the workbench configured.

[Paper](https://doi.org/10.1109/tpwrs.2024.3380528) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
