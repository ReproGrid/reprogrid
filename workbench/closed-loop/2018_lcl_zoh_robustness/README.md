# Closed-loop workbench study

An editable three-phase switching bridge, LCL filter, grid branch and sampled current regulator reproduce the core operating conditions. Table VI resonances measure about 2511.8, 2335.1 and 3978.4 Hz, within the registered 10 Hz gate on both grids. PCC feedforward damps the Filter I insertion transient and the Filter II 2.5-to-5 A step. It increases oscillations in Filter III.

A separate small-signal pulse measures each Table VI frequency. The Fig. 22 raster yields roughly 2.26–2.38 A and 4.58–5.01 A at the two plateaus. The package records both native grids and their differences. Bench loop gains, insertion and sampling timing, losses and current limiting are unspecified. Some lossless ring amplitudes exceed the measured traces.

搭建三相开关桥、LCL 滤波器、电网支路和采样电流控制。表 VI 三组谐振频率复算约 2511.8、2335.1、3978.4 Hz，两种步长均通过原定 ±10 Hz。滤波器 I 接入电感后出现振荡，开启 PCC 前馈后衰减。滤波器 II 的 2.5→5 A 阶跃中前馈降低了振荡，滤波器 III 开启前馈后振荡增长。

表 VI 的频率由独立小脉冲测得。图 22 稳态三相电流的原图读数约为 2.26–2.38 A 和 4.58–5.01 A，工作台阶跃记录附主网格和半步长读数。原台架增益、插入和采样时钟、损耗和限流细节未公开，部分理想无损振荡幅值明显超过原图。

Table V and VI, 700 V DC, 300 V line-to-line RMS, 50 Hz grid and 10 kHz PWM. Original LCL and grid inductances, 20 or 10 kHz current sampling, and one computation tick. Includes grid inductance insertion, a 2.5 to 5 A reference step and unit PCC feedforward activation.

[Paper](https://doi.org/10.1109/tpel.2017.2784685) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
