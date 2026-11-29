# Closed-loop workbench study

For the allowable choice p=5, q=3 and any finite positive β, the printed spatial-derivative surface in Eq. (26) is nonzero at the maximum of the paper’s own linear TEG power curve. A rational certificate proves this without numerical integration. At 80 °C and β=8, ideal regulation of the printed surface gives 0.94481 A and 11.05242 W, while the source maximum is 1.55556 A and 13.06667 W. Two independent operating-point circuits and a continuous power sweep corroborate the separation.

The counterexample concerns Eqs. (26)–(27) in the UTS author manuscript. A surface using a time derivative as in Eq. (28) is a different controller and needs its own plant and convergence analysis. The FPGA sampling, firmware, actual β/p/q, raw traces and the efficiency denominator are unavailable. The experimental capture time, maximum power and 99.91% efficiency remain unverified.

在允许的 p=5、q=3 和任意有限正 β 下，式 (26) 印刷的电流导数滑模面在论文自身线性热电源的最大功率点取非零值。有理数证书直接证明这一点。在 80 °C、独立选取 β=8 时，理想调节至该滑模面给出 0.94481 A、11.05242 W，真最大功率点为 1.55556 A、13.06667 W。两个独立工作点和连续功率扫描对这一分离给出电路验证。

反例适用于 UTS 作者稿式 (26)–(27)。式 (28) 中把导数解释为时间导数会得到另一种控制器，需要其自身的被控对象和收敛证明。缺 FPGA 采样与固件、实装 β/p/q、原始轨迹和效率分母。样机的到达时间、最大功率及 99.91% 效率均待核实。

UTS author manuscript, Eqs. (14)–(15), (22), (26)–(28). Nine equal TEG modules at ΔT=80 °C; linear array emf 16.8 V and internal resistance 5.4 Ω. Ideal averaged Boost witnesses at 39 Ω, a continuously swept electronic load, and switched Boost sensitivities with 0.22 µH, 0.47 µF, 2 ms PWM, 12/39 Ω. Values of β=8, p=5 and q=3 are independent permitted choices.

[Paper](https://doi.org/10.1109/TIE.2022.3152007) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the printed sliding surface and `python3 energy_check.py` to evaluate the same operating point independently from symmetric measurements of quadratic source power. Both checks use exact rational arithmetic and the Python standard library. See [Proof and scope](THEOREM.md).
