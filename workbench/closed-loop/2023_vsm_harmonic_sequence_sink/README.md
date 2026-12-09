# Closed-loop workbench study

The editable ReproGrid circuits recreate three-phase average bridges, grid branches and virtual impedance ports. All 10 theoretical peak currents and 5 fifth-harmonic line-voltage values in Tables III and IV meet the registered ±0.1 A and ±0.2 V tolerances on both grids and in both runtimes. Eight additional circuits measure sensitivity to retaining the filter capacitor. Configuration C amplifies the injected fifth-harmonic PCC voltage by 1.40×, consistent with the paper’s prediction.

Two of the ten published bench current values agree within the registered ±0.2 A. A hardware comparison requires the original current regulator, full swing and excitation loops, DSP sampling and limits, and time-aligned bench waveforms. The capacitor sensitivity runs and table checks cover the declared ports only. The full control system and hardware remain unverified.

在 ReproGrid 工作台搭建三相平均桥、线路和虚拟阻抗端口。表 III–IV 的 10 项理论峰值电流和 5 项五次谐波线电压，在两种步长和两个运行环境中均达到预先登记的 ±0.1 A、±0.2 V。另有 8 个算例保留滤波电容，评估该近似的灵敏度。构型 C 的五次谐波并网点电压放大到注入值的 1.40 倍，与原论文的理论预测一致。

按预先登记的 ±0.2 A 与原文台架电流比较，10 项仅 2 项通过。还需原电流调节器、完整的转子摆动与励磁环、DSP 采样与限幅设定及台架时序波形。保留电容的灵敏度另列，整机闭环和硬件暂未验收。

Table I: 15 kVA, 650 V dc, 230 V RMS phase-to-neutral and 50 Hz. Each disturbance is 5% and applied separately. A and C implement the ideal current-source port relations, B and E close feedback with measured current, and D is the direct voltage-source baseline. The trapezoidal solver uses 0.5 and 0.25 µs steps with the same 1 µs control clock. Use `node replay.cjs --trace-project C-n5-series/C-n5-series.peproj.json --trace-out traces` and `python3 analyze_release.py --case C-n5-series --traces traces` (NumPy) to repeat the table comparison and independent nodal check.

[Paper](https://doi.org/10.1109/TIE.2022.3222642) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
