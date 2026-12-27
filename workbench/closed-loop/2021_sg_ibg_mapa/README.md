# Closed-loop workbench study

The grid drops from 1 to 0.1 pu. Measured generator currents and converter voltage close the swing and algebraic PLL loops in the positive-sequence circuit of Fig. 1(b). Figure 2 reports critical clearing times of 264, 328 and 241 ms for A, B and C. Both grids bracket the limits at 264.2–264.3, 328.2–328.3 and 241.1–241.2 ms. Both ends of each interval meet the archived ±1.2 ms tolerance. An unstable equilibrium limits A. The maximum angle permitted by the PLL limits B and C.

Case B uses a 0.5 pu generator rating following Fig. 4(a). Keeping a 1 pu rating raises its limit to about 542 ms. The PLL and current controls in Fig. 3 are not fully specified. In the independent three-phase average model, the rotor turns back after 270 ms clearing and slips after 280 ms. These runs explore model sensitivity. Figure 3, switching and hardware remain unverified.

电网电压从 1 降至 0.1 pu。用图 1(b) 的正序电路测量同步机电流与变换器端压，闭合转子摆动和代数锁相环。图 2 的 A、B、C 临界切除时间为 264、328、241 ms。两个步长都将边界夹在 264.2–264.3、328.2–328.3、241.1–241.2 ms，各区间两端均落在归档容差 ±1.2 ms 内。A 受不稳定平衡点限制，B、C 受锁相环最大允许功角限制。

B 按图 4(a) 将同步机容量取为 0.5 pu。若保留 1 pu 容量，临界时间升至约 542 ms。图 3 未给出锁相环与电流控制器的完整参数。独立三相平均桥在 270 ms 切除后仍回摆，280 ms 出现滑极。该试验只说明模型和参数影响，未验收图 3、器件开关或硬件。

## Three original comparisons

The accepted manuscript defines a constant internal generator voltage behind reactance, a current-controlled converter and an infinite bus. Figure 1(b) omits electromagnetic transients, current-loop dynamics, PLL dynamics and resistance. Its analytical assumptions apply to Figure 2. The base is 10 MVA, 690 V and 50 Hz. The grid voltage dips at 0.5 s. Converter current changes from active injection to reactive support and back. The original comparison archive uses an absolute 1.2 ms tolerance. The date of its initial selection has not been established.

| Fig. 2 | Converter I | Mechanical power | SG rating | Paper (ms) | PHIL bracket (ms) | Independent (ms) |
|---|---:|---:|---:|---:|---:|---:|
| A | 0.5 | 1 | 1 | 264 | 264.2 to 264.3 | 264.2258 |
| B | 1 | 0.5 | 0.5 | 328 | 328.2 to 328.3 | 328.2502 |
| C | 1 | 1 | 1 | 241 | 241.1 to 241.2 | 241.1250 |

Case B uses the constant-total-capacity comparison in Figure 4(a). Relative to a 1 pu SG rating, the machine reactance doubles and inertia and damping halve. The series line reactance is unchanged. Holding generator rating fixed instead, with mechanical power still 0.5 pu, gives 541.8 to 541.9 ms. For case A, halving damping gives 244.5 to 244.6 ms. Raising the retained grid voltage to 0.2 pu gives 326.3 to 326.4 ms. These are sensitivity tests.

## Reading the projects

The first 14 settings implement lossless positive-sequence circuits. Two cross-coupled transconductances per branch implement I = ΔV / (jX) in real and imaginary coordinates. Transducers feed measured currents to the rotor swing and measured terminal voltage to the algebraic PLL. Averaged cells act as controlled phasor ports, with 1 numerical unit per pu. Their rails have no physical DC-link interpretation. The PLL removes the last injection from terminal voltage and translates the open-circuit voltage to the new source settings before solving the stable zero-quadrature branch. The generator angle advances with midpoint EMF and measured electrical power. Branch currents are solved by circuit KCL, not read from the power-angle curve.

For each nominal case, the suffix is the dip duration in tenths of a millisecond. The lower endpoint turns back before the upper angular limit. The upper endpoint crosses the unstable equilibrium angle or leaves the PLL existence region. The Exit channel latches at that instant. Ignore subsequent held samples. Two additional case A runs use 260 and 270 ms. The controller periods are 100 and 50 µs, paired with 50 and 25 µs solver steps. The reported bracket uses a common 0.1 ms event grid. The denser search in protocol.json records exploratory placements only. PHIL records the output held over an interval at its right endpoint.

Independently, integrate squared speed deviation backward in angle from the limiting state, then intersect that branch with the fault-on trajectory using the analytical power-angle curve. Source comparisons are counted once per case. Convergence, power balance, loop residuals and negative controls add no paper comparisons.

## Independent three-phase probes

Seven EMT-prefixed settings use actual three-phase inductor branches, an averaged converter, a sampled synchronous-reference-frame PLL and current feedback with measured external voltage feedforward. All use a normalized phase-amplitude base, 6 pu rail span and a 500 Hz current-loop design. The generator power comes from measured phase currents. Initial currents follow the lossless power flow. Figure 3 does not provide the original controller implementation. The tested PLL gains (90, 2500) and (180, 10000) and R/X values 0 and 0.02 are independent choices. These trajectories cover 0 to 1.6 s only.

The default lossless three-phase run turns back for a 270 ms dip, unlike the Figure 3 outcome. A 280 ms dip causes both rotor and PLL slips. With doubled PLL bandwidth, a 270 ms dip causes a PLL slip on the 50 µs controller clock but no slip at 25, 12.5 or 6.25 µs. Each solver step is half the control period. Clock sensitivity and the unknown controller prevent an inference about the original method.

With NumPy and SciPy installed, run `python3 analyze_release.py` for the independent phase-plane test. To reopen every paired project and remeasure each interval, configure PHIL as below, then run `python3 analyze_release.py --replay`. Results are in `comparisons.json`. Each of the 21 configurations has its own separate refined project.

[Paper](https://doi.org/10.1109/tpwrs.2020.3033468) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
