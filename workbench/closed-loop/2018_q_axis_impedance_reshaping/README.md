# Closed-loop workbench study

At the Table I gain of −0.1 A/V, the 10 Hz resistance improves and the printed loop still has a negative real pole in [−1.1845, −1.1844]. Two exact derivations certify it. A measured-PCC and inductor-current feedback circuit reproduces alternating growth near −1.185 per sample on both grids. Separate three-phase averaged and switched bridges test sampling sensitivity.

The counterexample applies to the published discrete q-axis model at the Table I operating point. Three-phase PWM behavior depends on sampling phase and the voltage input convention. A 500 Hz feedforward filter suppresses the alternating mode in the shown circuit. The original DSP timing, step records and hardware behavior remain to be checked.

原表 Kqf＝−0.1 A/V 改善 10 Hz 阻抗实部，但按原式计算，闭环在 −1.1845 至 −1.1844 之间仍有一个负实极点。两个有理数推导均通过核验。工作台用实测 PCC 和电感电流闭环复现了相邻采样点交替增长，两种步长的倍率约 −1.185。另装入三相平均桥与实际 PWM 桥做时序核对。

反例限定在原式的离散 q 轴模型和表 I 条件。实际三相 PWM 对采样相位和电压输入口径敏感。500 Hz 前馈低通在给出的电路中抑制了交替模态，阶跃、原 DSP 时序和硬件数据还需逐项核对。

Table I and Eqs. (13), (16)–(20). Lc 2 mH, Lg 10 mH, Ts 100 µs, 100 V and 4 A on the nominal d axis. Both PIs use 15 and 300 with Tustin integration and one-tick calculation delay.

[Paper](https://doi.org/10.1109/tpel.2017.2777972) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 nodal_clock.py` to verify the exact negative-real pole bracket and the Nyquist endpoint. Both scripts use the Python standard library. See [Derivation and scope](THEOREM.md).
