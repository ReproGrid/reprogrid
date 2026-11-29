# Closed-loop workbench study

Eight averaged converters and four R–L links connect four microgrids. Local voltage/current feedback and integral states use the original gains. The four Fig. 6 current-reference steps produced a maximum node-voltage excursion of 0.05738 V at both steps, within the registered 0.05 ±0.02 V. Final current setpoints were 2.5, 3.5, 1.5 and 5.5 A.

The experiment changes converter current references as described on p. 28. Local loads and DC input voltages are unpublished. The main case uses 2 A in parallel with 48 Ω per bus and a 100 V supply; 24 Ω and open shunts were also tested. Switching ripple, leader-based secondary control and hardware remain open.

四组微网、八个平均变换器与四段 R–L 馈线按原文接线，分别反馈电压、电流及误差积分。按图 6 的四次电流给定值阶跃，最大节点电压偏差 0.05738 V，半步长 0.05738 V；原文约 0.05 V，登记容差 ±0.02 V。末态四路受控电流跟踪 2.5、3.5、1.5、5.5 A。

按原文第 28 页，改变的是变换器电流给定值。论文未报告各母线实际负载和直流源电压。设每节点 2 A 并联 48 Ω，另测 24 Ω 及无并联电阻；输入母线假定 100 V。图示高频开关纹波、领航二次控制和硬件尚待验证。

Fig. 6: Four microgrids, eight averaged converters and four R–L links. Tie lines close at 0.5 s and four converter current-reference changes follow at 1.5, 2.5, 3.5 and 4.5 s. Tables I–III provide all filter, line and state-feedback gains.

[Paper](https://doi.org/10.1109/TPWRS.2018.2884876) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
