# Closed-loop workbench study

Measured voltage and current close two sequence PLLs and the proportional-resonant regulator of a three-phase averaged bridge. Three runs identify each faulted network and a fourth checks it. Applying Eqs. (17)–(19) gives all 12 equilibrium limits in Table IV within the archived ±0.01 pu band at 20 and 10 µs. For the largest difference, a line-to-line fault at a positive-sequence angle of +90°, the fine grid gives 0.728972 pu against 0.72 pu.

These boundaries test the existence of synchronized operating points. With a double line-to-ground fault and a positive-sequence angle of −30°, the estimate is 0.7675 pu. The paper gives 0.76 pu for equilibrium and 0.73 pu for hardware in the loop. The probes do not measure the onset of instability. Original timing, filtering, clipping, fault inception angle and bench traces remain open. The simulation and HIL columns are unverified.

三相平均桥用端电压和电流闭合双序锁相环与比例谐振电流环。每种故障用三组实跑数据辨识正负序端口，第四组检验。把端口代入式 (17)–(19)，表 IV 的 12 个理论电流边界在 20 和 10 µs 步长下均符合归档容差 ±0.01 pu。最大偏差约 0.008972 pu，来自两相短路、正序电流角 +90°，表值 0.72 pu，细步长复算 0.728972 pu。

理论边界只判定同步工作点能否存在。两相接地、正序角 −30° 时，理论栏为 0.76 pu，复算约 0.7675 pu，原硬件在环栏为 0.73 pu。探针没有直接测量失稳电流。仍缺原始控制时序、滤波与限幅细节、故障起始角和台架记录，未验收仿真与硬件在环两栏。

## How to read the results

Only the equilibrium analysis entries of Table IV are compared. The original project archive specifies ±0.01 pu for each entry. This is separate from the 0.01 pu incremental current sweep used by the authors for simulation and HIL. The accepted manuscript gives the fault network in Figs. 5–6 and Table I, conditions in Table III, and the measured and theoretical columns in Table IV on PDF page 9.

| Fault | Sweep | Positive angle ° | Negative angle ° | Paper pu | 20 µs pu | 10 µs pu |
|---|---|---:|---:|---:|---:|---:|
| SLG | positive | -30 | 90 | 1.42 | 1.421093 | 1.421098 |
| SLG | positive | 90 | 90 | 1.10 | 1.100694 | 1.100697 |
| SLG | negative | -90 | -30 | 0.54 | 0.539148 | 0.539150 |
| SLG | negative | -90 | 90 | 0.41 | 0.417414 | 0.417415 |
| DLG | positive | -30 | 90 | 0.76 | 0.767503 | 0.767505 |
| DLG | positive | 90 | 90 | 0.59 | 0.596359 | 0.596360 |
| DLG | negative | -90 | -30 | 0.92 | 0.924267 | 0.924270 |
| DLG | negative | -90 | 90 | 0.71 | 0.716301 | 0.716303 |
| LL | positive | -30 | 90 | 0.94 | 0.939156 | 0.939159 |
| LL | positive | 90 | 90 | 0.72 | 0.728970 | 0.728972 |
| LL | negative | -90 | -30 | 1.13 | 1.131747 | 1.131750 |
| LL | negative | -90 | 90 | 0.87 | 0.875871 | 0.875873 |

For the positive sweep, the negative current is fixed at 0.2 pu for SLG and 0.5 pu for DLG and LL. For the negative sweep, the positive current is 0.5 pu. A common increasing-frequency angle convention applies to both phasors. Negative sequence enters the stationary frame through conjugation.

## From an editable circuit to a theoretical boundary

The model uses 9 MVA, 110 kV and 50 Hz bases and a 120 kV grid. Impedances are in per unit on the common base. The numeric voltage and current bases for the workbench are 1 V and 1 A phase peak. A floating averaged bridge drives the choke, two transformer leakage impedances, two line sections and the grid. The transformer phase rotations are absorbed into local sequence angles. The grounded return reproduces the parallel zero-sequence paths of the grid and the second transformer with its adjacent line. SLG grounds A, DLG connects B and C to a common fault resistor, and LL connects B to C. Fault resistance is 0.01 Ω on the 110 kV side. Numerical links in DLG are 1e−9 pu each.

The two sequence channels use the complex-coefficient representation of the dual generalized integrator, gain 1.414, driven by measured voltage and the positive PLL frequency. Both phase regulators have gains 100 and 2000. The stationary current controller uses 10 + 200 × 20s/(s²+20s+ω²), with ω = 100π rad/s. The interpretation of PR bandwidth, bilinear realization, 6 pu DC rail, ramp and initial angles are independent implementations. The current feedback includes the choke. The terminal voltage probe is on its grid side.

Each fault is present from the start. The current command ramps between 20 and 100 ms. Each run lasts 0.6 s. The last five cycles provide measured current and voltage phasors. Three positive/negative amplitude pairs (0.20, 0.10), (0.50, 0.10) and (0.20, 0.25) identify the affine map U = E + ZI at 50 Hz. The fourth pair (0.50, 0.25) is reserved for validation. The probe angles are −90° and +90°. The orbits in the figure show that fourth run. Only the measured terminal pairs enter the fit. The on-fault AC network is linear, so the map then applies to the other sweep angles, independent of the probe controls.

We continue the zero-q solution from zero swept current and retain positive d voltages and negative own-angle slopes. A fold of the coupled equations or a zero d component ends the tracked branch. The analysis does not assert global uniqueness or dynamic stability. The largest voltage error on a held-out probe is below 0.0000004 pu. The change in the calculated limits is below 0.0000051 pu on halving the electrical step. The full-resolution refinement files preserve all recorded samples. Small control ripple remains. Numerical grid checks and independent sequence calculations add no paper matches.

## Checking the package

Run `python3 analyze_release.py` with NumPy and SciPy for the independent sequence circuit, grid sensitivity and one-at-a-time inverse fits. Add `--replay` with the workbench configured to measure both grids, check trajectory hashes and recompute all twelve comparisons. [Settings](protocol.json) · [Signed errors and margins](comparisons.json). Each .half.peproj.json is a refined copy of the corresponding circuit.

[Paper](https://doi.org/10.1109/tpwrs.2021.3098393) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
