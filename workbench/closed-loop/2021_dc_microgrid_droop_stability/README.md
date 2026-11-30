# Closed-loop workbench study

Two exact witnesses test the choices of H in Eqs. (18)–(23). At 65 kW, state-dependent H gives an initial derivative of +8.808×10⁸ while Eq. (19) gives −1.690×10⁸. With H fixed at the 190 V equilibrium, starting at 182 V and 375 A gives +5.079×10⁷. Both initial voltages are inside the specified band. Independent rational calculations and native terminal readings confirm both signs.

The witnesses limit the proposed large-signal proof. Four-branch local limits are 3.103 and 3.750 kW, with nearby perturbation runs on both grids. Five of six table checks meet the paper-specific tolerances; the 6 mF intersection misses the 0.0005 Ω band by an absolute error of 0.000571 Ω. Carrier timing, integral gains, current limiting and bench protection remain conditional.

对式 (18)–(23) 的两种 H 取法分别构造了精确反例。65 kW 下，若 H 随电压更新，实际初始导数为 +8.808×10⁸，式 (19) 给出 −1.690×10⁸。若将 H 固定在 190 V 平衡点，从 182 V、375 A 出发，导数仍为 +5.079×10⁷。两处工作电压均在原运行带内。两套有理数计算及工作台电压、电流的独立读数一致。

反例限定了所给李雅普诺夫函数的大信号证明。四路变换器的局部边界复算为 3.103、3.750 kW；两种步长下的邻近负荷扰动已列出。六项表格对照中，按论文专用原协议通过五项，6 mF 交点电阻误差 0.000571 Ω 超过 0.0005 Ω。开关时钟、内环积分增益、限流和实物保护属于独立假设或待补资料。

Table II 200 V, 0.048 Ω, 50 µH and 25 mF; high-voltage points in the 180–220 V band. Two exact initial slopes, Table III/V boundary checks, and four Table IV converters with separate current feedback.

[Paper](https://doi.org/10.1109/tpel.2020.3019311) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` to differentiate the printed candidate and `python3 sylvester_check.py` for the independent Lyapunov-equation solve. `python3 analyze_release.py` gives the local port-admittance limits. See [Derivation and scope](THEOREM.md).
