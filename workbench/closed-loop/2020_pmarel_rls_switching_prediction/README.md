# Closed-loop workbench study

At 700 rpm the original four-parameter RLS selects three-phase switch states. Unsaturated Table I constants require 295.33 V, whereas Fig. 4 flux curves require 166.09 V, inside the 173.21 V continuous range on a 300 V bus. With f = 0.94 the mean final dq currents are -4.411/4.064 A versus −4.42/+4.05 A. All three forgetting factors pass the registered reachability check at both time steps.

Only positive single-axis flux curves are printed. Odd magnetization around the permanent-magnet offset and negligible cross-saturation are assumptions. Original numerical maps and sample time are unavailable. The joint boundary is an independent operating-point test; Fig. 6 itself contains the d-axis step. The unsaturated, secant and sampling sensitivities are retained.

原四参数 RLS 选择三相功率桥开关矢量。700 rpm 时，表 I 未饱和常数预测需 295.33 V；按图 4 两轴饱和磁链则需 166.09 V，在 300 V 母线的 173.21 V 连续范围内。f=0.94 时末段 dq 平均电流 -4.411/4.064 A，目标 −4.42/+4.05 A。三种遗忘因子均以两步长通过登记的可达性判据。

图 4 只给单轴正电流磁链；绕组磁化对负电流的奇对称延拓和忽略交叉饱和为独立假设。逐点数字磁链表和原采样周期缺失。联合边界为独立工作点测试，图 6 本身只有 d 轴阶跃。另存未饱和、工作点割线和采样周期敏感性。

Table I 300 V and 700 rpm; switched PM-assisted reluctance synchronous machine, measured phase currents and original four-parameter two-sample RLS predictive switch selection. Fig. 4 scalar flux curves are digitized and implemented as a winding voltage correction updated 32 times per control interval.

[Paper](https://doi.org/10.1109/tie.2019.2956407) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
