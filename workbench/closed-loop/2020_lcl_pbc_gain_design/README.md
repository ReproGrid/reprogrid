# Closed-loop workbench study

All four archived targets fall within tolerance. The inner loop settles in 1.039 ms with 20.78% overshoot, the middle loop in 4.459 ms, and the nominal resonance is 2652.58 Hz. A separate three-phase average bridge with a PLL and state feedback gives 12.87 to 6.44 A peak at the fundamental on the weak grid.

The lossless model in Eq. (12) reaches 1.3655 at 487 µs, above the 1.30 design ceiling. At 1.6 mH with fixed estimates it has two right-half-plane poles. Winding losses can restore stability. The independent observer tracks poorly on the weak grid. Observer gains, derivative filters, winding losses and timing remain unverified. Hardware failure cannot be inferred.

图 4、图 6 的设计阶跃与标称谐振共四项在原容差内。内环调节时间 1.039 ms、超调 20.78%，中环 4.459 ms，谐振 2652.58 Hz。另建三相平均桥、LCL、锁相环和反馈控制，直接测量状态时，弱电网的 A 相基波峰值从 12.87 A 降至 6.44 A。

式 (12) 的无损模型在 487 μs 已达 1.3655，超过 1.30 的设计上限。L₁ 增至 1.6 mH 且估值不变时有两个右半平面极点，串联损耗可使其恢复稳定。独立观测器在弱电网跟踪不佳。尚需核对观测器增益、微分滤波、实测绕组损耗和采样延时，不能据此判定硬件失效。

## Scope and replay

Run `python3 analyze_release.py --replay` with NumPy, SciPy, Node and PHIL. The program reopens 16 circuits on both solver grids, verifies saved hashes and recomputes comparisons. The archived registration date is unknown. Only the following four historical absolute tolerances count.

|Design quantity|Source|Tolerance|Main|Half step|Independent|
|---|---:|---:|---:|---:|---:|
|Fig. 4 settling, ms|1.03|0.06|1.039|1.039|1.0383|
|Fig. 4 overshoot, %|20|1.5 points|20.785|20.780|20.788|
|Fig. 6 settling, ms|4.46|0.10|4.459|4.459|4.4568|
|p. 7 resonance, Hz|2654|8|2652.582|2652.582|2652.582|

Settling uses the archived 2% band. Figures 4 and 6 concern the design loops. Figure 12 concerns hardware. The editable L, LC and LCL tests use 1.2 mH per arm, 6 µF, gains 8, 0.02 and 4, a 150 µs lag, a 0.2 µs controller clock and 0.1 and 0.05 µs solver steps. The steps of 1 A, 0.3 V and 60 µA prevent clipping in the derivative feedforward. A 30 µs pulse excites passive resonance before feedback begins.

### Two checks within the reduced model

For Eq. (12) at nominal estimates and zero resistance, the unit step reaches 1.365501705 to 1.365501708 at 487 µs. The rational Taylor calculation bounds the remainder below 1e-11. This exceeds the stated 30% overshoot ceiling. With the other gains fixed, the sampled peak reaches 30% near r1 = 3.72. This sensitivity check does not select a replacement controller.

At fixed estimates the Routh first column has two sign changes for L1 = 1.6 mH and none at 1.2 mH. An independent state matrix gives rightmost real parts of +8.241 and −41.733 per second. At 1.6 mH about 0.0200 ohm per arm reverses the sign. The waveform growth estimate uses successive peak-to-trough swings from 8 to 39 ms. This observation applies to the lossless approximation used for the design analysis.

### Independent implementation

An average 350 V bridge feeds a 110 V RMS, 50 Hz grid through the LCL circuit. The 10 kHz clock holds both grid and bridge samples. Main and fine steps are 12.5 and 6.25 µs. The d command ramps to 12.86 A over 30–40 ms and drops to 6.43 A at 80 ms. Phase A fundamental peaks use 55–75 and 115–135 ms. The grid inductance is 0 or 4.8 mH. The near case uses 2 mH for L1. Measured states, a separate stationary-frame observer and the additional integral term are compared separately. Assumptions include 0.1 ohm per winding, a 30 Hz PLL, a 750 Hz derivative filter, one sample of delay and observer poles of 0.68, 0.75 and 0.82. Changing delay, bandwidth or grid conditions can produce clipping and grid-sensitive loss of tracking in our observer replica. Extreme simulated currents reflect absent protection. These cases do not verify laboratory THD, switching ripple, protection or hardware stability.

[Paper](https://doi.org/10.1109/tpel.2019.2963200) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
