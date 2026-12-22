# Closed-loop workbench study

Static transfer limit in Table II. Set reactive power to zero at the PCC using the converter current before the shunt capacitor in Fig. 1. At 0.935 pu active power and an assumed 1 pu grid source, six circuit measurements give critical reactances of 0.74472 and 0.74471 pu at 10 and 5 µs. Both meet the reproduction tolerance of ±0.005 pu around the reported 0.74 pu. Independent load flow gives 0.74468 pu.

One static comparison. Moving the zero-Q measurement to the line side gives an analytical limit of 0.59090 pu. The meter location is ambiguous. Oscillations grow from the continuous initial state. Periodic initialization verifies only the operating point. The Fig. 7(b) DC equivalent does not validate dynamic stability, PV boost and MPPT, switching losses or hardware.

表 II 的静态输电极限。按图 1，在并联电容前以变流器支路电流计算并网点无功，令其为零。取有功 0.935 pu，电网等效电压假设为 1 pu。由六组电路实测功率估算临界电抗，10 与 5 µs 步长分别得到 0.74472、0.74471 pu，落在原文 0.74 pu 的复现容差 ±0.005 pu 内。独立潮流解为 0.74468 pu。

仅计一项静态对照。改用电容后的线路电流计算零无功，解析极限为 0.59090 pu。原文未明确测量支路。用连续模型初值直接启动时振荡增长，改用周期初值只验证工作点。模型采用图 7(b) 的直流等效支路，未核实动态稳定性、阵列升压与最大功率跟踪、开关损耗或硬件。

Table II. P = 0.935 pu, 260 V line-to-line, 400 kW base, 60 Hz, 500 V link. Fig. 7(b) R-L port, Table I gains, 0.0543 F from the text. The Thevenin voltage is assumed to be 1 pu. Voltage feedforward, PLL, DC and reactive loops control a three-phase averaged bridge. Run python3 analyze_release.py with NumPy, Node.js and REBUILDIEEE_EMT_STUDIO set to the installed workbench. The measured-power search uses six nearby operating points. See references.json for numerical shooting and comparisons.json for per-case readouts. No original waveforms are included.

[Paper](https://doi.org/10.1109/tste.2021.3061296) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
