# Closed-loop workbench study

How slowly can the conventional PI hybrid flux observer track a surface PMSM? Page 6 gives about 20 rpm, with an archived tolerance of ±1 rpm. Using Tables IV and V, we apply opposite flux pulses in a three-phase inverter current loop. Angle errors separate at 20.4 rpm and converge at 20.5 rpm. The two grids give 20.493 and 20.480 rpm. An independent six-state linearization gives 20.463 rpm. This counts as one local threshold.

Figure 19 shows discrete speed steps on a bench. It does not identify the continuous boundary. Our independent speed loop loses tracking on the 1 rpm step and is grid sensitive. Inertia, limits, speed gains, timing and the DC base remain unverified. Substitution of Eqs. (47) and (48) gives half the constant in Eq. (49), with the same stability sign at nonzero speed. These observations do not establish failure of the physical drive.

传统 PI 混合磁链观测器在多低的转速下会失去局部稳定性？论文第 6 页给出约 20 rpm，归档容差 ±1 rpm。按表 IV、V 的表贴电机和增益，在三相逆变器电流环中对估计磁链施加正负小扰动。20.4 rpm 时角误差间距扩大，20.5 rpm 时缩小。两个步长识别的边界为 20.493 和 20.480 rpm，独立六状态线性化给出 20.463 rpm。只计一项局部边界。

图 19 是台架分档降速，不能直接读出连续边界。独立速度环在 1 rpm 阶跃未能保持跟踪，结果对步长敏感。惯量、限幅、速度环参数、降速时序和偏置基值仍待查。式 (47)、(48) 代入得到的常数项为式 (49) 所列值的一半，在非零转速下判稳符号相同。这些结果不足以判定原机失效。

## Scope and replay

Use Python 3 with NumPy and SciPy. Run `python3 analyze_release.py --replay` with the PHIL installation specified below. The script checks both trace hashes and recomputes comparisons from each editable drive. See protocol.json for the manuscript digest, measurement windows and assumptions. The original date of threshold registration is unknown.

* **PI boundary** For the 14-pair, 0.515 Wb, 21 mH, 4.1 ohm surface machine, a 5 kHz flux observer supplies the electrical angle and speed to the current controller. The three measured currents and delayed commanded voltages drive the observer. A 150 V carrier-averaged inverter feeds the motor. The main tests constrain rotor speed with a dynamometer and command current for 43 Nm. No rotor measurement enters the controller. The conventional observer uses Kp = 42.42 and Ki = 900. At 0.2 s the two runs perturb beta flux by ±0.0000515 Wb. For 20, 20.4, 20.5 and 21 rpm the growth rate is the slope of log half-separation of electrical angle errors from 0.70 to 1.35 s. Linear interpolation brackets the local zero. Eqs. (29)–(33) with no saliency and an independent rotating-frame Jacobian agree. Secondary windows and two free-shaft speeds are sensitivity checks only.
* **DC injection** Tests start in motion. Offset denotes an alpha voltage step at 0.2 s, with a local 30 rpm EMF base unless specified otherwise. At fixed speed, the P observer gives 7 Hz angle amplitudes of 0, 7.77 and 15.67 degrees for 0, 0.05 and 0.10 pu. The servo cases compare P, PI and adaptive PI with the same 43 Nm brake. A separate 5 rpm case uses its own base. The open control disconnects the observer from the current loop and holds a prescribed angle ramp. It is a negative control.
* **Staircase** Six speed commands from 30 to 1 rpm use independent dwell times and no imposed offset. PI and adaptive PI both lose tracking. The last adaptive interval changes materially on halving the step. The separate constrained 1 rpm case cannot validate free-shaft performance. No hardware, zero-speed, startup, protection, PWM-ripple or full-paper acceptance is claimed.

[Paper](https://doi.org/10.1109/tte.2026.3664801) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
