# Closed-loop workbench study

The printed conditions of Theorem 2 in the accepted manuscript do not guarantee finite-time reaching. Even with CB=+1, the paper’s gains 13 and 1.3, bound D=1 and constant disturbance −1, the nonzero surface −7/130 is invariant. With an allowed negative orientation the surface grows away from zero. Two independently executable exact checks and six native RL feedback runs are provided.

A separate three-boost model exercises the 10-to-8 kW load change and DG1 opening at the original times. Active-branch powers do not consistently meet the registered ±5 W in Table I. The full sixteen-rule gain set, power-stage component values and PSIM file are unavailable. These theorem counterexamples do not establish failure of the reported three-converter experiment.

经原文接受稿式 (25)、(36) 核对，定理 2 所列条件不足以保证有限时间到达。即使 CB=+1，采用论文增益 13 和 1.3、扰动界 D=1 和恒定扰动 −1，非零滑模变量 −7/130 可恒定不变。另一个 CB=−1 的允许例子沿远离滑模面的方向增长。两个有理数证明均可独立运行，六组原生 RL 闭环工程验证了数值轨迹。

另搭建了三台实际平均升压功率级，按原时刻执行 10→8 kW 和 DG1 断开。表 I 活跃支路的功率未在各工况均达到 ±5 W。原文未公开完整 16 组模糊滑模反馈矩阵、功率级元件值及 PSIM 文件；定理反例不能推定其特定三机算例失败。

Exact scalar specializations of Eqs. (24), (25) and (36). Separate three-boost baseline uses Fig. 5 network, original Case 1 switch schedule and Table I ±5 W protocol.

[Paper](https://doi.org/10.1109/tsg.2018.2797127) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` to specialize the manuscript equations and `python3 terminal_flux.py` for the independent volt-second certificate. Both use exact rational arithmetic in the Python standard library. See [Proof and conditions](THEOREM.md).
