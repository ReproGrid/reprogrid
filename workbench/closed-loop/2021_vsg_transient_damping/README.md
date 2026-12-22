# Closed-loop workbench study

First swing in Fig. 3(a). With 48 mΩ, 12 mH and 314 rad/s from Table I, phase voltage drops from 100 to 60 V peak. Measured voltage and current feed active power, reactive droop and high-pass damping back to the averaged bridge. For five gains over 0.56–1.65 rad, the worst angular speed RMSE against the source curves is 0.00756 rad/s. Both 2 and 1 µs steps meet the original 0.020 rad/s limit.

One first-swing comparison. Gain bases of 2 kW and 2 kvar are inferred. At gain 60 pu the published trajectory passes the saddle angle. The circuit does not cross within 2.7 s of the sag. The zero-resistance region of Fig. 4 remains discrepant. The full stability boundary, inner loop, protection and hardware remain unverified.

图 3(a) 的首摆。表 I 的 48 mΩ、12 mH 和 314 rad/s 下，电网相电压峰值由 100 V 降至 60 V。三相平均桥反馈实测电压和电流，虚拟同步机按有功、无功及高通阻尼调节桥臂。五档增益在功角 0.56–1.65 rad 内对原图的最大转速偏差均方根误差为 0.00756 rad/s，2 与 1 µs 步长均满足原门槛 0.020 rad/s。

只计一项首摆对照。增益基值按 2 kW、2 kvar 推定。增益 60 pu 时，原图越过不稳定平衡角，本模型在跌落后 2.7 s 内未越过。图 4 的零电阻稳定区仍有差异。未核实完整稳定边界、内环、保护或硬件。

Fig. 3(a), Table I. Score the first rising branch at 201 angles from 0.56 to 1.65 rad. Gain bases 2 kW and 2 kvar are inferred. The 400 V DC supply, 100 µs control clock, ideal inner tracking and absence of protection are implementation assumptions. Run python3 analyze_release.py for independent continuous and algebraic checks. To remeasure the errors, supply the accepted Aalborg manuscript locally with python3 analyze_release.py --replay --paper manuscript.pdf (NumPy, SciPy and PyMuPDF). This checks the paper digest and reopens both time steps. No source curves are included.

[Paper](https://doi.org/10.1109/tpel.2021.3074027) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
