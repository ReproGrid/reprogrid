# Closed-loop workbench study

Native equilibria give 715.515 and 357.758 rad/s at 46 kW, and a critical capacitance of 20.63193 mF at 30 kW and 125 rad/s. All three original comparisons passed. Small 20 W pulses gave growing voltage oscillations at 20.60 mF and decaying oscillations at 20.66 mF, bracketing the boundary at both steps.

The Fig. 1 regulated-source approximation uses an averaged buck modulator, independently assumed 250 V supply and explicit L/C network. The HIL source inner loops, load converter and losses are unspecified. The three-source system and HIL stability margin remain open.

原生电路复算单源工作点，46 kW 时得到 715.515、357.758 rad/s，30 kW、125 rad/s 时电容临界值为 20.63193 mF，三项均在原容差内。另用 20 W 小脉冲测得 20.60 mF 的电压振荡包络增长、20.66 mF 的包络衰减，两个步长均把临界值夹在其间。

按图 1 的受控电压端口模型连接真实 L/C 和负载，采用理想平均降压调制及独立设定的 250 V 供电。HIL 变换器内环参数、负载输入级和损耗未报告。三电源系统和 HIL 临界状态尚待验证。

Single-source model of Fig. 1 and Tables I–II, with a 200 V setpoint, 0.2 Ω filtered droop, 1 mH line, physical bus capacitor and controlled constant-power load. The 43→45 kW test uses the Fig. 7(b) 715 rad/s setting.

[Paper](https://doi.org/10.1109/TPEL.2023.3243138) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
