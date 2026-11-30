# Closed-loop workbench study

At the 90% shift of Table I Set 1, the full R–L characteristic in Eq. (11) has a growing pole pair near 3.785 kHz with real part about +11505/s. Two executable proofs certify a finite pole and a separate high-frequency family. Fig. 4 omits the current derivatives in Eqs. (7)–(8) and can settle on the same workbench. Of 32 Fig. 6 comparisons across the two impedance sets, 22 meet the original tolerances on both grids.

The counterexample concerns the full local impedance and unity-amplifier assumption of the printed characteristic. The measured-PLL variant, nominal-frequency variant, Set 2 ratio sensitivity and source-meter powers are recorded. The bench amplifier response, actual PLL settings, effective Set 2 components and Table II power windows are unavailable.

表 I 第一组移阻 90% 时，式 (11) 的完整 R–L 模型在 3.785 kHz 附近有一对增长极点，实部约 +11505/s。两份可执行证明分别核对有限频率根和高频根族。图 4 按式 (7)–(8) 省略电流导数，在同一工作台上可稳定。两组电路对图 6 的 32 项逐项复测，22 项在两种积分步长下均落入原容差。

结论限于论文给出的完整移阻特征方程及单位功放假设。源侧阻抗、电流和数字接口可编辑。另测了同步角频率和闭环 PLL、第二组标注阻抗比的敏感性与归一化功率。台架功放频响、实际 PLL 参数、第二组有效元件以及表 II 的功率窗口仍待原始记录。

Table I, Set 1 at 50 Hz: software 0.8+j0.3124 Ω, hardware 0.16+j0.0628 Ω. Amplifier, forward and feedback transport 130/30/40 µs. Unity PA. 90% virtual shift. Both tabulated impedance sets, FBF, and two different local-shift implementations are measured.

[Paper](https://doi.org/10.1109/tie.2023.3269467) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the finite pole and `python3 delay_chain.py` for the independent high-frequency delay certificate. Both use the Python standard library. See [Derivation and scope](THEOREM.md).
