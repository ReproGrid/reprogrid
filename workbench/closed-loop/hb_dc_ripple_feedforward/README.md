# Closed-loop workbench study

An editable half-bridge, filter inductor and resonant current regulator reproduce seven low-frequency voltage checks from Eqs. (3)–(5) within ±0.012 pu on both grids. In the 45 V / 5 kHz no-load circuit, symmetric sampling reduces the 100 Hz term from 1.192 V to 0.055 V, compared with 1.217 V and 0.241 V read from the laboratory figures. The workbench and independent Fourier integration also reproduce the Fig. 7 modulation spectrum.

The Fig. 5 and Fig. 7 bus traces contain sine ripple components where the text uses cosines. Both phase conventions were replayed. The Fig. 5 uncompensated second-order current component is about 0.298 pu from the plot. The digital PR gain sweep does not reach it. The Fig. 14 residual is sensitive to sensor lag and gain. The original sensor transfer function, switch dead time and measured samples remain open.

用工作台搭建了半桥、滤波电感和电流谐振闭环。式 (3)–(5) 的 7 组低频电压对照在两种步长上均通过原定 ±0.012 pu。按表 I 搭建 45 V、5 kHz 空载试验电路后，单次采样时，100 Hz 电压分量由约 1.192 V 降为 0.055 V，原图实验读数约为 1.217 V 和 0.241 V。图 7 的调制频谱也用工作台和独立积分复算。

图 5、7 母线曲线读出两项正弦纹波，文字写的是余弦。两种相位均有复算。图 5 未补偿电流的二次谐波原图约为 0.298 pu，本批数字谐振增益扫描未达到该幅值。图 14 的 100 Hz 实验残余对电压测量延时和增益敏感。原传感器响应、开关死区和实验采样记录仍待核验。

Figs. 5–7 and 12–14. Physical half-bridge, real inductor and measured-voltage normalization. Table I 45 V open circuit, 50 Hz fundamental, 5 kHz switching, modulation depth 0.9 and Eq. (25) ripple. Original low-frequency equation-comparison threshold ±0.012 pu.

[Paper](https://doi.org/10.1109/tpel.2020.2996418) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
