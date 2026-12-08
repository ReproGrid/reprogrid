# Closed-loop workbench study

At the original 64 V and 5 kHz, a selected sector-I command of 20 V at 30° produces 23.0940 V under the manuscript’s Eq. (9). Exact volt-seconds give 20 V and the switched workbench gives 20.0457 V on both grids. Shared-leg states also determine the two disputed Table I entries, and Table III motors run in current feedback.

The exact result is limited to Eq. (9) and Table I of the available manuscript. At the Fig. 9 operating points, the speed-held adaptive average gives 19.83 V versus the measured 22.09 V. Initial rotor phase, DSP timing, the speed-loop state, switching dead time, and original current and THD data remain open.

在原 64 V、5 kHz 的共享桥臂内，取两电机 20 V、30° 的扇区 I 测试指令。作者稿式 (9) 给 23.0940 V；伏秒解给 20 V，开关电路双步长实测约 20.0457 V。另核对 Table I 的 (I, IV) 与 (I, VI) 两项，并用表 III 双电机完成电流闭环。

反例限定于作者稿的式 (9) 与表 I。采用原 600/300 rpm 指令和定速轴时，图 9 自适应平均电压复算 19.83 V，原台架为 22.09 V。仍缺实机初相、DSP 更新时序、速度环状态、开关死区与原电流和 THD 记录。

Figure 1 five-leg wiring, Figure 2 vectors, 64 V DC, 5 kHz period and Table III motor windings. The selected witness commands both sectors to 20 V at 30 degrees, with a documented ±0.3 V diagnostic comparison band. The separate Figs. 7 and 10 cases hold shaft speeds and use the direct Eq. (6) update.

[Paper](https://doi.org/10.1109/TIE.2023.3245221) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the exact adjacent-vector geometry and `python3 volt_seconds.py` for independent pole volt-seconds and the shared-leg sector assignments. See [Derivation and scope](THEOREM.md).
