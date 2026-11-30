# Closed-loop workbench study

At 45° standstill the Table I terminal-current norm gives 0.7538, against 1.0660 on the right of Eq. (15). Independent exact checks give a factor of √2. With Fig. 8 PI gains, a 1 Hz shaft dither gives -4.78 dB from the current norm and -3.01 dB after correcting its gain. The source curve gives about -2.98 dB. From a 3.1° initial error the 20 ms criterion is met with 2.84° remaining.

The shaft sensor serves only as an independent meter. Rotating-injection filters, absolute injection voltage and hardware fixed-point scaling are unavailable. Magnetic polarity and bench validation require a nonlinear flux map. The two zero-seed checks share the single Fig. 9 trajectory.

表 I 电机在 45° 停转时，由端电流算得检测量幅值 0.7538，式 (15) 右式为 1.0660。两种独立推导给出固定的 √2 倍率差。图 8 的 PI 在 1 Hz 转轴摆动下，原电流归一化给出 -4.78 dB，补偿倍率后为 -3.01 dB，原图约 -2.98 dB。真实初差 3.1° 时，20 ms 检测判据满足时仍差 2.84°。

转轴传感器仅用于测量。旋转注入滤波器、实际注入幅值和硬件定点归一化未公开。线性停转模型不能提供磁极极性，磁饱和与台架部分仍需独立的磁链数据。图 9 两个零种子检验共用原文同一条轨迹。

Table I motor, Fig. 4 delayed pulse pairs, Figs. 8–13 PI and ESO. Both rotating and pulsating voltage injection drive actual three-phase terminals. Two exact derivations, original 5 kHz PWM / 10 kHz control, averages, device runs and independent dynamometer dithers.

[Paper](https://doi.org/10.1109/tpel.2017.2773094) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 terminal_pulses.py` for the current-norm and independent winding calculations. Use `python3 analyze_release.py manuscript.pdf readback.csv` with NumPy and PyMuPDF for Figures 8 and 9. See [derivation and scope](THEOREM.md).
