# Closed-loop workbench study

Three-phase average bridges and physical 3 mH filter and 5 mH grid inductors close the classic αβ and dq oscillator loops using measured phase currents. The four Table II reactive-error magnitudes at 0, 50, 100 and 200 µs are 0, 0.085268, 0.185779 and 0.446030 pu, within the previously registered ±0.035 pu tolerance. A separate nonzero-reference dq trial at 200 µs gives P=0.250313 and Q=0.099214 pu.

Table II leaves its references, η and damping unspecified. Zero references, η=0.2 pu, μ=0 from Sec. III-A1 and an inferred 0.3 pu, 10 Hz high-pass virtual resistance are used. The signed convention of Eq. (15) and the table requires confirmation. The undamped trial checks growth classification only; μ=0.05 is a separate sensitivity. Inner loops, PAFF parameters for Figs. 13–16, PWM and bench records remain open.

三相平均桥、3 mH 滤波和 5 mH 电网电感、实测相电流闭合经典 αβ 与 dq 振荡器。表 II 的 0、50、100、200 μs 四项无功误差幅值实测 0、0.085268、0.185779、0.446030 pu，均满足原登记 ±0.035 pu 容差。200 μs 的 dq 非零参考内部对照实测 P=0.250313、Q=0.099214 pu。

表 II 的参考值、η 和阻尼取值未明示；采用零参考、η=0.2 pu、§III-A1 中 μ=0，并增加 0.3 pu、10 Hz 高通虚拟电阻。式 (15) 定义的有符号误差与原表符号待核对。无阻尼工况仅验证增长分类，μ=0.05 为独立灵敏度。原内环、图 13–16 的 PAFF 参数、PWM 与台架录波待验。

Table III 200 V DC link, 57.15 V phase peak, 11.66 A phase current base, 50 Hz, 3 mH plus 5 mH. Eq. (11) harmonic oscillator history is delayed in the αβ frame; Eq. (8) dq reference divider uses delayed DC magnitude. 10 µs controller clock, 5 and 2.5 µs integration steps; 0.5% amplitude perturbation. Separate algebraic phasor polynomial and zero-delay modes can be reproduced using python3 analyze_release.py protocol.json --independent-only with NumPy. Original magnitude comparisons are four; remaining tests are internal.

[Paper](https://doi.org/10.1109/TPEL.2025.3556325) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
