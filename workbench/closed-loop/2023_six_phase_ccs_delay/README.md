# Closed-loop workbench study

Six physical bridge legs drive two isolated stars. Four measured current axes close the predictive controller. The Fig. 8 direction of bias reduction survives averaging, explicit switching and both integration grids. At 64/128 intervals per carrier the uncorrected bias is −49.1/−43.8 mA; with integral correction its magnitude is below 0.04 mA. Weight/noise sweeps and the Fig. 9 speed schedule are included.

Figure 8 vector traces give a measured bias change from about −9.85 to −1.54 mA over 1.5–4.9 s. No magnitude tolerance is published. The observed hardware amplitudes remain open. The physical one-high-leg test gives 100 V alpha; for binary gate inputs the two scale factors in Eq. (6) give 33.33 V against 100 ± 0.2 V. Input scaling, noise, shaft inertia and speed PI are incompletely specified.

六桥臂逆变器驱动双星形感应机，实测四轴电流闭合预测控制器。图 8 的稳态偏置改善方向在平均桥和逐管开关模型、两种积分步长均复现。64/128 格开关计算中，未补偿偏置为 −49.1/−43.8 mA，补偿后绝对值均小于 0.04 mA。另附图 7 的加权与噪声扫描及图 9 的转速阶跃。

图 8 矢量曲线在 1.5–4.9 s 的实测偏置从约 −9.85 降至 −1.54 mA，原文未给幅值容差，硬件偏置幅值尚未复现。单上管导通时实测 α 电压为 100 V；若式 (6) 的六项输入取二进制门信号，双重归一化给出 33.33 V，超出 100 ± 0.2 V。量纲约定、采样噪声、转动惯量和速度 PI 未完全公开。

Two isolated three-phase stars; six-leg inverter, 300 V, 8 kHz, 6 µs dead time. Eq. (17) correction gain 0.01, 0.35 A direct current, quadrature steps ±0.5 A. Separate speed-return schedule 450/1500/450/0 rpm.

[Paper](https://doi.org/10.1109/tie.2022.3206703) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
