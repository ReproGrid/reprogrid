# Closed-loop workbench study

The physical three-phase averaged bridge uses the authors’ published parameters. All four ordinary-passivity classifications and both registered grid-strength stability directions match Fig. 2. The oscillation decays at SCR 3 and grows at SCR 10. The dominant real parts from the independent continuous model are −0.783 and +0.0173 per second. Independent linearizations of the device and grid ports reproduce the selected Fig. 2(c) ordinates to within 0.00184 in signed-log plot units.

The author transient script defaults to SCR 2 and 10, while Fig. 2(d) labels 3 and 10. All three are included. At SCR 10 the digitized 8–10 s frequency RMS is 0.000279 pu, the continuous equation gives 0.000293 pu and the first-order-hold native bridge gives 0.000321 pu. Zero-order hold produces faster growth. The paper specifies no waveform-amplitude tolerance. These are numerical experiments.

用作者公开参数在三相平均桥上重建图 2。四种相对阶数的普通被动性判定和两种电网强度的稳定性方向共六项均符合登记结果。SCR=3 时扰动衰减；SCR=10 时振荡增长，独立连续模型的主导极点实部分别为 −0.783 和 +0.0173 s⁻¹。图 2(c) 从物理端口分别建立设备与电网的二输入二输出小信号模型，所选频点与原曲线的最大纵轴差为 0.00184。

作者瞬态脚本默认运行 SCR=2 和 10，图 2(d) 标作 3 和 10，工程保留了三种条件。SCR=10 时，图中的 8–10 s 频偏有效值读为 0.000279 pu，连续模型为 0.000293 pu，采用一阶保持的工作台工程为 0.000321 pu；零阶保持下增长更快。均为仿真结果，原图未对波形幅值给出容差。

Fig. 2(a–d). 50 Hz, P=1 pu before a 0.05 pu power-reference step at 1 s, Rg=0.01 pu, Lg=1/(SCR ω₀), M=5, D=10. Cascaded voltage and current regulators, physical L-C filter, grid RL branch and averaged three-phase voltage source converter. Author MATLAB settings are pinned in the protocol.

[Paper](https://doi.org/10.1109/tpwrs.2026.3731445) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
