# Closed-loop workbench study

With Fig. 3’s two original samples and effective voltage durations, physical three-wire slopes yield −5.2017, 4.6182 and 0.5835 A against −5.20, 4.61 and 0.59 A, all within ±0.02 A. The printed Table II slopes miss phase A. The independent 66° fixed-shaft four-switch realization also meets all three targets at 512 gate ticks per period and both EM integration steps.

Fig. 3 does not specify speed, flux or whether its dwell times include dead time. Separate 4 µs gate blanking increases the B/C discrepancies. In the 200 rpm Fig. 4 setup, phase-A estimation RMSE falls from about 0.267 to 0.085 A, but reconstructed THD is about 14.9% and 14.4% versus 6.49% and 2.49% on the bench. The 6 A reference and PI are independent assumptions.

按图 3 原始两个采样值和有效作用时间，物理三线斜率给出三相 −5.2017、4.6182、0.5835 A，全部达到实测 −5.20、4.61、0.59 A 的 ±0.02 A。表 II 印刷斜率的 A 相超差。独立四开关电路在 66° 定轴和 512 格门信号下，也在两种积分步长达到三个原指标。

图 3 的转速、磁链和死区如何计入作用时间未知。若另加 4 µs 空白时间，B、C 相偏差增大。图 4 的 200 rpm 闭环中，A 相平均电流估计误差由约 0.267 A 降至 0.085 A，重构电流 THD 约 14.9% 和 14.4%，未复现台架 6.49% 和 2.49%。6 A 参考和电流环为独立选择。

540 V split rail and physical four-MOSFET bridge, 4.2/10.1 mH, 0.18 ohm, three pole pairs, 8 kHz feedback. The Fig. 1 sensor measures positive minus negative rail-conductor current. Two readings at the Fig. 3 interval midpoints drive the Eq. (8) estimator and independent current PI.

[Paper](https://doi.org/10.1109/tie.2018.2838114) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
