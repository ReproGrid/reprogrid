# Closed-loop workbench study

A three-phase bridge, LC filter, RL feeder and Fig. 2 feedback realize all six Table II cases. The native waveforms match 1 of the twelve reduced-pole components within the original tolerances. Independently evaluating the reduced Eq. (33) gives 11/12. Positive reactive derivative destabilizes Case 3 and negative derivative restores decay in Case 4.

Table II refers to the reduced F6 poles. In Case 1 the complete native circuit gives a weak growing mode near +3.6+j198.5/s versus −6+j181/s in the table. Current PI gains, capacitor-branch damping and voltage-loop gain allocation remain uncertain. The calculated operating iq is −0.0236 pu versus approximately −0.04 pu in the paper. Original hardware waveforms and the Case 2 table/formula mismatch remain open.

用三相平均桥、LC 滤波、RL 馈线和图 2 双环完成表 II 六工况。按原容差，把实测无功模态与原降阶根比较，12 个分量中 1 个通过；按原式 (33) 独立计算为 11/12。图示参数下，正无功导数使案例 3 不稳定，负导数使案例 4 衰减。

原表给出降阶 F6 根。完整电路案例 1 在两步长出现约 +3.6+j198.5/s 的弱增长模态，原表为 −6+j181/s。电流 PI、滤波支路阻尼和电压环增益分配未完全公布。图示初始 iq≈−0.04 pu，名义潮流解为 −0.0236 pu。原装置响应及案例 2 的表式差异仍未解释。

27 projects implement six Table II control settings, matched small-signal pairs, voltage/frequency steps, tripled feeders and controller sensitivities. Run python analyze_release.py with NumPy and REBUILDIEEE_EMT_STUDIO.

[Paper](https://doi.org/10.1109/tsg.2017.2717869) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
