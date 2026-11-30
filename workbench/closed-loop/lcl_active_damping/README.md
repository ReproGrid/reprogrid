# Closed-loop workbench study

A three-phase switching bridge connects the LCL filter, dq current PI, capacitor-current feedback and measured DC voltage loop. Five of six Fig. 4 classifications pass on both grids. A 6.6 A DC supply gives 414.996–414.998 V in the six operating points against 415 V in Table I. Signed dq injection at 2.29 kHz measures about 9.8 and 20.5 dBΩ at 5 and 15 Ω damping, versus 9.31 and 20.44 dBΩ read from Fig. 6 at the same frequency.

The 8 kHz high-pass case remains bounded, including a 0.5 s run. The paper’s continuous delay approximation gives a dominant real part of +19.15/s. With one-sample latching, three sampled filter implementations give decay. The 27 Ω impedance depends on step and injection size. Impedance probes are independent checks without a registered acceptance tolerance. DSP latch timing, pointwise bench spectra and weak-grid measurements remain open.

三相开关桥接入 LCL、dq 电流 PI、电容电流反馈和直流电压外环。六项图 4 稳定性分类在两个步长上通过五项。按表 I 输入 6.6 A 时，六种工况的直流工作点为 414.996–414.998 V，原值 415 V。用正负 dq 扰动测得 2.29 kHz 端口阻抗，阻尼 5 Ω 和 15 Ω 时分别约 9.8 和 20.5 dBΩ，原图 6 同频读数约 9.31 和 20.44 dBΩ。

8 kHz 高通工况仍未复现失稳。按原文连续延时近似，主导极点实部为 +19.15/s；假定一拍锁存、保留采样与保持后，三种滤波实现均给出衰减。27 Ω 的阻抗受步长和扰动幅值影响。阻抗检查沿用独立激励，没有原定容差。尚缺原 DSP 的更新时刻、原台架逐点扫频和弱网测量。

Table I and Figs. 2, 4, 6. A 415 V / 6.6 A source operating point, 1.9 mF dc bus, 120 V rms / 60 Hz grid, 2.5 mH / 10 µF / 0.6 mH LCL filter, 8 and 20 kHz switching; Fig. 4 uses a 1.5-sample continuous delay approximation. Original 1.2 A measurement threshold for 1.8–3.3 kHz ringband RMS.

[Paper](https://doi.org/10.1109/tie.2017.2696494) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
