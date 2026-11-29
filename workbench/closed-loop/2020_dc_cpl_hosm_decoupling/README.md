# Closed-loop workbench study

Three 20 kHz boost stages, independent inductors and capacitors, two higher-order sliding-mode observers per unit and the Fig. 2 energy controller run together. At 1,000 and 950 W, the switched model gave 600.75/399.64 W and 438.11/219.52/292.62 W. All five plateau readings met ±2 W at both steps and in the averaged model.

At 1.2 kW the switched result was 554.1/276.8/369.4 W, matching the ordering in Fig. 15(b) and its 6:3:4 ratio. The prose reverses the latter values, so two of the original eight prose checks remain outside tolerance. Cycle-averaged sensing and a 1 mΩ tie are assumptions; same-phase point sampling missed the bands. Disconnection at 0.5 s and hardware remain open.

三个 20 kHz 升压桥、各自的电感和电容、两组高阶滑模观测器与能量坐标控制按图 2 搭建。对 1 kW、950 W 两个平台，开关模型五个端口功率分别为 600.75、399.64 W 和 438.11、219.52、292.62 W。主步长、半步长及平均模型均满足原容差 ±2 W。

1.2 kW 时，开关模型三路功率为 554.1、276.8、369.4 W，与图 15(b) 的颜色顺序及 6:3:4 一致；正文列出的后两项顺序相反，八项历史检查中的两项保留超差。开关模型采用每载波平均传感、1 mΩ 联络开关；同相位单点采样会超差。0.5 s 断开及硬件仍待验证。

Fig. 15 through 0.49 s. Three 100 V boost stages, each with a 2 mH choke, 470 µF capacitor and its own two higher-order sliding-mode observers. A 250 W CPL is added, the third operating unit connects, and 250 W is removed. Feedback uses the paper’s energy-coordinate controller and Table I gains.

[Paper](https://doi.org/10.1109/TSG.2019.2923536) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
