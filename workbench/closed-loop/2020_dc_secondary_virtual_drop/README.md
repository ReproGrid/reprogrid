# Closed-loop workbench study

Four PWM buck stages, physical feeder inductances, local voltage/current PI loops, and the Eq. (12) secondary feedback reproduce the four resistive-load plateaux. The switched model gave 42.332, 48.000, 48.000 and 48.000 V. All fall within the original figure readouts of 42, 48, 48 and 48 V ±0.5 V at both solver steps.

The 3 mH buck-stage choke, its current feedback, and the 10 ms control filters are independent implementations of unspecified inner-stage details. Fig. 5 constant-power tests had timestep-sensitive results and remain unverified. Transient overshoot and hardware have no validation here.

四路 1.25 kHz 降压桥、馈线电感、双闭环 PI 与式 (12) 的环形二次反馈共同驱动阻性负荷。开关模型四段母线平台为 42.332、48.000、48.000、48.000 V，两个步长下均满足图 4(b) 的 ±0.5 V 容差。

降压级内部电感 3 mH、其电流反馈与控制滤波 10 ms 为补充建模条件。图 5 恒功率工况对步长敏感，仍待核实；暂缺瞬态超调及硬件验证。

Fig. 4(b), Table II. Four 100 V buck stages and a four-node ring, 48 V setpoint. Secondary enabled at 2 s, 5 to 2.5 ohms at 4 s and back at 6 s. Switched model uses 1250 Hz PWM.

[Paper](https://doi.org/10.1109/tsg.2019.2956515) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
