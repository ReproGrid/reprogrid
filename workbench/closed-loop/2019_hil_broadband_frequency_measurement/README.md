# Closed-loop workbench study

Three original injection protocols excite a physical three-phase 2 mH network and closed controls. The measured PLL crosses at 19.682 Hz with 65.495° phase margin; five of six registered checks pass on both grids. At 19.541 Hz the five-period continuous phase is −114.65°, whereas the principal fifth root gives +29.35°, a 144° branch difference.

The full FFT grid is spaced at 2.4426 Hz for the 11-bit, 5 kHz code versus the paper’s approximately 4.9 Hz. The phase counterexample applies to the principal-root implementation. PLL gains are inferred from design targets; the 65.495° result lies just 0.005° below the tolerance limit. Actual amplifier delay, loop-shaping gains, ternary code and laboratory noise are unavailable. The 35° and 63° current-loop lab margins remain open.

依图 10 在一组三相、2 mH 的原生闭环电路进行 PLL、端口和正交电流环三类注入。两种步长下 PLL 交越为 19.682 Hz、相位裕量 65.495°，六项预登记对照通过五项。实测五周期在 19.541 Hz 的连续相位为 −114.65°；对复数乘积直接取主五次根得到 +29.35°，相差 144°。

11 位、5 kHz 序列的全部 FFT 频点间隔是 2.4426 Hz，原文标约 4.9 Hz。主根反例仅涉及未处理分支的实现。PLL PI 按原设计目标推得，65.495° 距容差上限仅 0.005°；原功放延迟、电流控制器调参、三值码与硬件噪声仍缺，图 13/14 的 35°、63° 未复现。

Two independently commanded three-phase averaged amplifiers and three physical 2 mH chokes close the PLL and current loop. Real chip-clock injections and 20 kHz sampling. To recompute the measured spectra and branch test, set REBUILDIEEE_EMT_STUDIO and run python analyze_release.py with NumPy.

[Paper](https://doi.org/10.1109/tie.2018.2860543) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
