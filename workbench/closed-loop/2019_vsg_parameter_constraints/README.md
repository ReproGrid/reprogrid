# Closed-loop workbench study

With source inertia, damping and grid data and zero virtual impedance, both Eq. (8) crossover bounds hold while the full model has an unstable pair near +0.646/s. Independent calculations verify the roots and the native terminal circuit measures +0.648/s free growth. A separate switched LC converter with cascaded PIs meets the two original Case 1 Fig. 5 power gates.

The full Case 3 switched circuit misses both Fig. 5 power gates. Its printed second-order closed-loop model has real pole part −3.0606/s. Case 2 nearly cancels the line inductance at the printed precision. Virtual-impedance dynamics, current feedforward, saturation and startup affect results. Original switching files and hardware remain unverified.

在论文列出的惯量、阻尼和线路参数下取零虚拟阻抗，式 (8) 两项交越条件都成立，完整模型仍有一对实部约 +0.646/s 的极点。两种独立计算核实了这对根，工作台端口电路测得自由振荡增长约 +0.648/s。另用开关桥、LC 滤波器及双 PI 重跑了图 5，工况 1 的有功峰值和末值均在原容差内。

工况 3 的开关模型未通过图 5 的峰值和末值。原文的二阶闭环在该工况的极点实部为 −3.0606/s。工况 2 的虚拟负电感在印刷精度内使总电感近零，电流前馈、滤波、饱和与启动状态仍有不确定性。原始开关模型与硬件均未验证。

10 kV, 1 MW, 50 Hz, three-phase LC converter, measured power swing, nested dq PI, three Fig. 5 steps, time/frequency measurements, separate exact tests of Eqs. (1)–(8).

[Paper](https://doi.org/10.1109/tpwrs.2019.2896853) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 line_jacobian.py` for independent exact calculations. Use `python3 analyze_release.py manuscript.pdf readback.csv` with NumPy and PyMuPDF for the source Bode and time axes. See [the model, inequalities and evidence](THEOREM.md).
