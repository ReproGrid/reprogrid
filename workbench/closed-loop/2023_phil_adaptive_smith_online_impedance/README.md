# Closed-loop workbench study

Measured-current feedback reproduces the Fig. 8 stability comparison at both time steps. With 1 Ω and 1 mH both the uncompensated and matched branches settle. With 0.769 Ω and the caption’s 0.7692 mH, uncompensated oscillations grow and matched compensation settles. A separate study computes the frozen-predictor stability boundary.

Fig. 9 gives 2.88 times nominal with a registered ±0.03. At 600 µs, Eq. (16) gives 2.6456 and the exact crossing gives 2.8044, both outside that tolerance. The prose inductance of 7.692 mH settles. This test uses known matched or frozen impedance, with amplifier, GSDFT excitation and timing, online update and the 90 kVA hardware still open.

按图 8 图注、表 I 及原 R–L 条件搭建测量电流反馈闭环。两种步长均核实：1 Ω/1 mH 的未补偿和匹配补偿均收敛；0.769 Ω/0.7692 mH 的未补偿振荡增长，匹配补偿后收敛。另独立重算冻结补偿的稳定边界。

图 9 报 2.88 倍、原容差 ±0.03；600 µs 按式 (16) 得 2.6456，精确穿越得 2.8044，均超差。正文的 7.692 mH 单独复算为稳定。本试验采用匹配或冻结的已知模型，仍需原放大器、GSDFT 激励和时序、在线换版与 90 kVA 台架记录。

Fig. 8: 10 V step, 3 Ω software impedance, 8 kHz amplifier model, 600 µs total delay. The figure-caption loads are 1 Ω/1 mH and 0.769 Ω/0.7692 mH. The registered comparison is stability with and without a matched predictor. Numerical Fig. 9 comparisons use the separate original ±0.03 ratio tolerance.

[Paper](https://doi.org/10.1109/TIE.2022.3224196) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
