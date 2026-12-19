# Closed-loop workbench study

Single-phase average H bridges, physical LC filters, line resistors and contactors close the Eq. (4) common-clock power droop with measured virtual resistance. On the Fig. 7–8 connection and load-change schedule, post-step active sharing ratios are 1.017930 and 1.027185, and reactive sharing ratios in both windows are near unity. Three of the four previously registered ratio targets meet ±0.03.

Before the load step, active ratios 1.052781 and 1.080040 exceed tolerance. Three-unit references and gains are unspecified; the hardware gain and normalized-gain sensitivity are disclosed. An independent average voltage-tracking loop with capacitor-current damping is used; the digital derivative realization of the printed Kvol/Kcur remains open. For Fig. 11(a), the nominal equal-line model gives ratios of about 1.03–1.05 versus 1.8; an inferred second line of about 0.52 Ω can explain the gap, pending calibration and bench waveforms. The printed Theorem 2 voltage-magnitude expression differs from the phase-resolved appendix.

单相平均 H 桥、物理 LC 滤波、线路与接触器接入式 (4) 同步时钟有功下垂和实测虚拟电阻闭环。按图 7–8 的三机接入和负荷时刻，阶跃后有功比为 1.017930、1.027185，两窗无功比均约 1，原登记四项比值中的三项满足 ±0.03。

阶跃前有功比 1.052781、1.080040 超差。三机参考及增益未报告；沿用台架参数并单列标幺增益敏感性。采用独立平均电压跟踪及电容电流阻尼，原 Kvol/Kcur 的数字微分实现尚缺。图 11(a) 台架有功比 1.8 在标称等线路下复算约 1.03–1.05，反求 R2 约 0.52 Ω 可接近；原支路标定与台架录波待验。定理 2 正文电压幅值式与附录的正余弦项有差异。

Table II: 120 V RMS, 60 Hz, 250 V DC, 63 µH and 1 µF filters and nominal 0.2 Ω branches, single-phase full bridges. Fig. 7–8 uses three inverter contactors at 0, 0.2 and 0.3 s with 3 to 4.5 kW (0.97 pf) load rating change at 0.4 s. Passive R–L load inferred from nominal rating, with 0.4 s startup pre-roll. Eq. (4) outer power droop with measured 1 Hz power filter and measured 0.2 Ω virtual resistance. Separate capacitor-current damping and resonant voltage regulation, not the original digital inner loop. Same 10 µs controller clock on 5/2.5 µs solver grids. Run python3 analyze_release.py protocol.json --independent-only with NumPy and SciPy for the independent network, polar identity and branch calibration sensitivity.

[Paper](https://doi.org/10.1109/TSG.2020.3037159) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
