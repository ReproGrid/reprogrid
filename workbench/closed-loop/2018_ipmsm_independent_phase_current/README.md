# Closed-loop workbench study

The four original PWM subregions produce exactly 6, 6, 6 and 4 leg commutations, on both time steps. In a separate 500 rpm test, samples from a single DC-link shunt feed the HF sequence angle estimator and the current loop. Mean torque is 15.429 N·m and electrical angle RMS error is 0.176 rad.

Four switching counts are verified from gate traces. The 8% voltage-domain reduction remains a separate vector-geometry check. The 500 rpm test infers magnet flux from nameplate torque/current and independently selects 1 kHz/25 V injection, PLL gains and current-loop bandwidth. Original magnet flux, injection settings and ADC latency are unavailable, leaving bench torque ripple and THD unverified.

四个原 PWM 子区域的真实三桥臂换相数分别为 6、6、6、4，正常和半步长均逐项精确匹配。500 rpm 独立试验由直流母线单分流器采样，经正负序高频估角和电流反馈驱动；平均电磁转矩 15.429 N·m，相位估计均方根误差 0.176 电弧度。

四项换相数由开关记录直接验证。8% 电压域缩减沿用既有的矢量几何校验。500 rpm 模型的磁链以铭牌转矩及电流推算，注入 1 kHz/25 V、位置锁相增益和电流环带宽独立选取。原台架的磁链、注入细节和 ADC 内部延迟缺失，不能据此确认原转矩纹波或 THD。

8 kHz PWM, original 10 µs minimum observation time, Table V 540 V switched VSI and salient IPMSM. Fig. 6(a–d) is tested separately from a 500 rpm 15 N m sensorless torque-command experiment.

[Paper](https://doi.org/10.1109/tie.2017.2767542) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
