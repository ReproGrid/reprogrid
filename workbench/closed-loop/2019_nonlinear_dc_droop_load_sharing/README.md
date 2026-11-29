# Closed-loop workbench study

Two voltage-sensing controlled source ports implement the elliptic droop law with an explicit feeder. The 380 V crossing gives summed output utilization 1.9718 pu, within the published 1.96 ±0.025 pu at both steps. Scope is the Fig. 11 elliptic characteristic.

The voltage–current characteristics model the paper’s static source ports. An independent 8 A/s ramp and 840 µF per port trace the curve. The linear baseline gave 1.8002 pu against 1.76 ±0.025 pu. Converter switching, efficiency, transient stability and hardware remain open.

按图 10 搭建两路感测端电压的受控功率端口与实际馈线电阻。图 11 的椭圆下垂在母线降至 380 V 时得到总利用率 1.9718 pu，两个步长均满足原登记值 1.96 ±0.025 pu。

按原图静态端口关系建模，以独立设定的 8 A/s 斜坡、每端 840 µF 电容描绘曲线。线性对照得到 1.8002 pu，超出 1.76 ±0.025 pu；器件开关、效率、瞬态稳定性及硬件尚待验证。

Figs. 10–11: two 400 V, 25 A controlled source ports, 20 V droop, 0.2 ohm feeder, rising load. Utilization is evaluated when the load bus crosses 380 V.

[Paper](https://doi.org/10.1109/tpel.2019.2893686) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
