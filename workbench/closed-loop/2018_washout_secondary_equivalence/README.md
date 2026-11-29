# Closed-loop workbench study

Three average bridges, LCL filters and two feeders close the Table I PI and outer loops. In Fig. 11 the largest frequency offset among three DGs at 4 s is about 0.000112 Hz, within the original ±0.01 Hz gate. Independently implemented instantaneous local PI and generalized washout give closely matching traces with the Fig. 13 unequal loads. Feeder switching and load sensitivities are included.

With 720 mH the Fig. 7 drops are only 0.00055 and 0.00163 Hz versus 0.14 and 0.24 Hz. The Fig. 11 peak error is about 0.011 Hz versus 0.524 Hz. Matching the two drops separately requires 40.8 and 55.0 mH. Current-feedforward F, transform normalization, physical wiring and raw HIL waveforms remain open.

三台原生平均桥、LCL 和双馈线接入表 I 内外环。图 11 加载后 4 s 三机最大频偏约 0.000112 Hz，在登记的 ±0.01 Hz 内。图 13 不等负荷下，独立实现的即时本地 PI 与广义洗出控制给出接近相同的三机波形。另提供馈线分合和电感敏感性工程。

原 720 mH 下，图 7 两次频降约 0.00055、0.00163 Hz，原文为 0.14、0.24 Hz；图 11 的瞬时最大频偏约 0.011 Hz，原文为 0.524 Hz。分别反求负荷电感约 40.8、55.0 mH 才匹配相应频降。原电流前馈系数 F、功率变换归一化、连接方式和 HIL 原始波形不明。

Three independent 650-V average bridges, three LCL plants, two R-L feeders and switched R-L loads. Local voltage and current PI feedback follows Appendix A.4–A.7. Run python analyze_release.py with NumPy and REBUILDIEEE_EMT_STUDIO set.

[Paper](https://doi.org/10.1109/tsg.2017.2647958) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
