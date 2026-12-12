# Closed-loop workbench study

The editable Table IV circuit reproduces the amplifier inductance, series resistance and HUT capacitor. Ring-down gives 20,069.53 rad/s against the 20,100 rad/s resonance described in the Fig. 5 discussion and the registered ±2% tolerance. Separate circuits measure CVI voltage and current feedback from 60 to 900 Hz and test two NVC wiring interpretations.

At the near-grid point the Fig. 2 unity voltage-feedback interpretation gives post-pulse growth of about 537/s. Bypassing that voltage path gives decay of about 208/s. The bench NVC wiring remains unverified. The optimal controller coefficients, harmonic amplitude and phase, acquisition timing and waveforms for Figs. 5–8 remain missing.

用工作台重建表 IV 的放大器电感、串联电阻和 HUT 电容。原文图 5 讨论给出共振约 20,100 rad/s，工作台从振铃得到 20,069.53 rad/s，符合原登记 ±2%。另在可编辑回路中复跑 CVI 的 60–900 Hz 电压和电流反馈响应，并比较 NVC 的两种接线解释。

近端工况中，按图 2 留下单位电压反馈，脉冲后的振荡包络增长约 537/s。旁路该反馈则按约 208/s 衰减。该对照仅适用于声明的模型，实际 NVC 接线待确认。图 5–8 的最优控制器系数、原谐波幅相、录波和时序仍缺。

The Table IV resonance model uses 0.026 Ω, 53.2 μH and 46.6667 μF. Baselines retain the Table IV 1950 Hz amplifier pole and the stated sensor, conversion and amplifier delays. The 0.5 and 0.25 μs solver grids share a 1 μs simulation control clock, approximating the continuous design with explicit 50 μs delays. The split ±25 V rails supply small-signal headroom. Export the passive trace with `node replay.cjs --trace-project resonance/resonance.peproj.json --trace-out traces` and analyze it using `python3 analyze_release.py --case resonance --traces traces` with NumPy. The separate NVC determinant calculation also uses SciPy.

[Paper](https://doi.org/10.1109/TIE.2020.3032918) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
