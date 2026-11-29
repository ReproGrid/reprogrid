# Closed-loop workbench study

The shaft-mounted PMSM runs the disturbance observer and constrained QP under all three load histories. Peak q-axis commands are 4.451, 10.000 and 3.712 A, respecting the published ±10 A reference limit. In Case II measured winding q current reaches 10.161 A (10.148 at half step); the reference limit does not bound instantaneous winding current.

The paper idealizes the current loop. The extended circuit assumes 36 V, 0.25 Ω, 0.4 mH and 100 Hz; sensitivity runs vary the bus, winding and loop bandwidth. Case II briefly has infeasible constraints at startup and uses the documented minimax fallback. Pointwise hardware agreement remains open.

按原三组扰动搭建带转轴和电流反馈的永磁机，运行非线性扰动观测器和约束二次规划。三组 q 轴指令峰值分别 4.451、10.000、3.712 A，均满足原文对参考电流的 ±10 A 限制。Case II 实际绕组电流可达 10.161 A（半步长 10.148 A），不能把参考限幅解释为瞬时绕组限流。

原文理想化内电流环。扩展回路中 36 V、0.25 Ω、0.4 mH 及 100 Hz 内环为独立假设；另有 24/48 V、电阻电感和带宽敏感性。初始失配的 Case II 短时出现不可行约束，记录了最小最大违约回退。未验证原逐点台架波形。

Figs. 3–5. Original three motion references/load histories, reported 1 kHz DSP update, 10% reduced inertia and the original CBF/observer gains. Three carrier-average full time horizons and a 20 kHz switched startup experiment.

[Paper](https://doi.org/10.1109/tie.2024.3384527) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
