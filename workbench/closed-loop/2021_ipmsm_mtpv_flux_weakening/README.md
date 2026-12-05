# Closed-loop workbench study

Using a 48 V three-phase averaged bridge, the Table III machine and measured-current feedback, two integration steps estimate the conventional current-circle cutoff as 4.1573 and 4.1577 pu. Fig. 8 gives 4.2 ± 0.1 pu. The study also records high-speed MTPV torque and the positive-current-magnitude check for the separate SPMSM branch.

The checked scope is the lossless Fig. 8 steady-state derivation. The test uses a selected dynamometer ramp and regulator gains. The conventional 4.10 pu torque exceeds the independent answer and remains open in the comparison record. Original inertia, load and speed-limit transients, PI settings, and six-step hardware switching also remain open. The Eq. (15) sign finding concerns the SPMSM branch. The bench uses an IPMSM.

在 48 V 三相平均桥、表 III 电机和实测电流闭环上，核对图 8 常规电流圆的零转矩速度界限。原文为 4.2 ± 0.1 pu；两种积分步长由实测电压反算 4.1573 和 4.1577 pu。另记录 MTPV 高速转矩和表贴式电机电流幅值检查。

核验范围是忽略定子电阻的图 8 稳态推导。工作台使用自定斜坡和控制增益。常规电流圆 4.10 pu 转矩超过独立解，见对照数据。原仿真惯量、负载轨迹、限速及电压 PI、实机六步 PWM 切换待核验。式 (15) 的符号问题适用于表贴式公式，原台架采用内嵌式电机。

Table III, 48 V DC, lossless Fig. 8 derivation. Two sub-ceiling endpoint voltages estimate the conventional cutoff; a third circuit above the limit checks clipping. The original 4.2 pu target has a 0.1 pu absolute tolerance.

[Paper](https://doi.org/10.1109/TIE.2020.3020029) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
