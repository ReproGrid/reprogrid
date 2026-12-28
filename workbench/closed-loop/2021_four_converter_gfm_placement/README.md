# Closed-loop workbench study

Six pairs of converters switch to grid-forming control in a ten-bus circuit. Measured branch voltages and currents give the reactances. All six generalized short-circuit ratios in Table I differ by less than 0.000048 at both 12.5 and 6.25 µs, within the archived ±0.00006. Buses 3 and 4 rank first at 5.771114 against 5.7711. Buses 1 and 2 give 3.150388.

Only the static Table I scores are accepted. Treating Table VI line entries as reactances recovers the published matrix. The overload location, magnitude, load model and sampling are independent choices. All-PLL amplitudes depend on step size. Figure 7 damping, switching and hardware remain unverified.

在十节点电路中分别将六对变流器切换为构网控制，按实测支路电压、电流反求电抗。表 I 的六项广义短路比在 12.5 和 6.25 µs 步长下最大绝对偏差均小于 0.000048，归档容差为 ±0.00006。节点 3 和 4 最优，原值 5.7711，复算 5.771114。节点 1 和 2 为 3.150388。

仅验收表 I 的静态布点指标。表 VI 的线路数按电抗解释可重建文中矩阵。过载位置、大小、负荷模型和采样时序由项目设定。跟网组的振幅随步长明显变化，未验证图 7 的动态阻尼、开关或硬件。

## Circuit and comparison

Table VI gives 50 Hz, 690 V and 1.5 MVA. Each balanced converter uses stationary alpha and beta averaged legs with an LCL filter, measured converter current, filter voltage and grid current. Equations (4) to (7), (11) and (12) set the PI current control, PLL and power loops or swing and voltage loops. We use split rails at ±2 pu, a 25 µs control period and midpoint modulation. Initialize from an AC power flow. The PLL units target P = 1, Q = 0. The forming units target P = 1 and unit filter voltage. Table VI supplies the loop gains. The two copies of each parallel line in Fig. 5 have twice the equivalent reactance. Interpreting the table numbers directly as edge weights gives 0.002177 instead of the all-PLL value near 3.00. We use reciprocals as weights.

Measure the alpha-axis voltage drop and current of each corridor. For parallel lines double the current on one of two identical branches. Fit X from trapezoidal integration of u = (X / ω₀)(di/dt + τ i) during three cycles. Eliminate buses 5 through 9 by a Schur complement. The paper's score deletes the two forming ports from the resulting matrix and takes the smallest eigenvalue. Static identification omits incremental shunts and assumes stiff forming terminals for the score. Realized dynamics retain the finite controller gains. Independently invert a four-port impedance assembled from shared paths to bus 10.

| Forming pair | Table I | 12.5 µs | 6.25 µs |
|---|---:|---:|---:|
| 1, 2 | 3.1504 | 3.150388 | 3.150388 |
| 1, 3 | 4.9270 | 4.927037 | 4.927037 |
| 1, 4 | 4.0239 | 4.023948 | 4.023948 |
| 2, 3 | 4.9437 | 4.943702 | 4.943702 |
| 2, 4 | 4.0338 | 4.033846 | 4.033846 |
| 3, 4 | 5.7711 | 5.771114 | 5.771114 |

The archived threshold is 0.00006 per score. Its registration date is unknown. The complete list is on p. 7, Table I. Table IV on p. 8 repeats three scores. They are counted once.

## Separate diagnostics

Overload cases include 0.5 pu resistive loads and 0.05 pu shunt capacitors at buses 6 and 8. We apply extra conductance at bus 8 from 0.20 to 0.22 s. This location and size are assumptions. With τ = R/L = 0.1 per second the third unit's 280 to 320 ms RMS power deviation from 1 pu at the finer step is 0.0350 pu with all PLLs, 0.0195 pu with forming units 1 and 2 and 0.00098 pu with units 3 and 4. The all-PLL result changes from 0.0545 pu on the coarser grid. Treat these as implementation checks. Alternate cases vary the swing frequency convention, time step, control clock, overload and whether 0.1 denotes R/X. In the extended all-PLL R/X sensitivity, clipping invalidates linear damping estimates.

The strict increase in Lemma III.3 requires care if grounding the infinite bus separates the feeders. Two unit-rated converters connected only via that bus with branch weights 2 and 5 give diag(2, 5). Pinning the second leaves the minimum at 2. Add coupling b > 0 and the gain becomes (sqrt(9 + 4b²) − 3)/2 > 0. Ordinary interlacing guarantees nondecrease. An irreducible grounded network with positive links has a strictly positive minimum-mode vector and cannot attain equality on a coordinate-constrained subspace. This boundary case leaves the ten-bus ranking intact.

Run python3 analyze_release.py with NumPy for the independent calculation, or use --replay with PHIL configured to regenerate comparisons from all circuits. The six standalone half-step files preserve electrical-step recording in the identification runs.

[Paper](https://doi.org/10.1109/tpwrs.2020.3042741) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
