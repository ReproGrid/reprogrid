# Closed-loop workbench study

The Manchester author manuscript’s Theorem 1 permits K₃=2.5. Four 100 Ω PCC loads give 0.48 A at 48 V, below each 1 A rating, and duty 0.48024. The exact Routh count gives two open-right-half-plane roots, +235.895 ± j1390.529 per second. Independent four-buck waveforms grow at 235.53 and 235.27 per second with 2 and 1 µs steps in the unsaturated region.

The finding is limited to the printed sufficient condition in this manuscript version. W=I makes Eqs. (9)–(11) and (13) coincide. Fig. 4 uses a different load and leaves individual current ratings and series resistance unspecified. Its trajectories and the laboratory implementation remain open.

曼彻斯特大学收录的作者稿中，定理 1 的增益上界允许 K₃=2.5。四个 PCC 各接 100 Ω，额定 1 A、工作电流 0.48 A、占空比 0.48024。在这个允许工况，严格 Routh 计算给出两个开右半平面根 +235.895 ± j1390.529 s⁻¹。工作台四路 Buck 在未限幅的小扰动区间实测增长率 235.53、235.27 s⁻¹，分别对应 2、1 µs 步长。

结论限于这版作者稿的印刷充分条件。反例采用 W=I，使式 (9)–(11) 与式 (13) 一致；原图 4 使用不同负荷且未给各台额定电流或串阻，图示波形和作者实物仍待验证。

Four 100 V averaged bucks; Appendix C electrical filters, control gains and time constants, equal 1 A ratings, chosen 100 Ω PCC loads, 0.05 Ω converter series resistance. A common 10 µA pulse excites the symmetric subspace.

[Paper](https://doi.org/10.1109/TPEL.2022.3202655) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the full-network invariant-subspace certificate and `python3 transfer_check.py` for the independently eliminated scalar characteristic equation. The physical transient is corroborating evidence. Both exact calculations use Python’s standard library.
