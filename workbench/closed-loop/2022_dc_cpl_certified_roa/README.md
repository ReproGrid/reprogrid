# Closed-loop workbench study

The 300 W one-bus command is 64.774 V against 64.8±0.15 V. Both native integration grids locate the 49-state recovery boundary within 59.383–59.461 V against 59.4±0.35 V. All 15 reconstructed designs in Tables II–VI have strict box certificates; 9 published rounded commands pass the same certificates. In the 14-bus grid all four projected corners return to equilibrium. Rational checks cover the whole 34-dimensional box at the printed dispatch, and several independent sector choices yield feasible dispatches.

The 14-bus certificate assumes one composite 1 mF per bus. Original sector direction, capacitor aggregation, 32 hidden starting coordinates and optimizer settings are unavailable. Command rounding can account for the Fig. 5 marker offset. Alternate capacitances, bus 7, switching ripple and load headroom are tested separately. Hardware validation remains open.

300 W 单母线的设计电压为 64.774 V，原文 64.8±0.15 V。两种积分步长在 49 个初态上的恢复边界落在 59.383–59.461 V，均通过原 59.4±0.35 V。表 II–VI 的 15 个独立设计均给出覆盖整个扰动框的严格证书，其中 9 个原文舍入电压也通过同一证书。14 母线按原文设定值求解，图 5 的四个投影角点均返回平衡。有理数校验覆盖 34 维扰动框全部初态，并独立重算了不同扇区下的调度。

14 母线基准采用每母线等效 1 mF。原始扇区方向、混合母线的电容合并方式、32 个未画出的初始坐标及求解器设置仍未知。原调度舍入可解释图 5 平衡点的小偏移。替代电容、空母线、器件开关与有限负载余量均有单列结果。仿真和连续模型证明的范围分别记录。

Tables I–VII; 300 W, 1 mH, 0.5 mF, 0.5 ohm nominal. Fourteen buses with five measured-current droop sources, eleven CPLs and twenty R–L lines. Original 500 V / 100 kW bases, ±90 V and ±30 A. Floating-point dispatch synthesis is checked by independent power flow and exact rational certificates at the published dispatch.

[Paper](https://doi.org/10.1109/tpwrs.2022.3167315) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.

See [derivations and replay commands](DERIVATIONS.md) for the one-bus sector design, 14-bus energy and SDP certificates, source dispatch and finite native basin.
