# Closed-loop workbench study

Where does the phase lag reach 45°? Fig. 22 gives the bandwidth and Fig. 8 gives the magnetic curve. Reconstructing the normalized observer input from three motor currents recovers PI gains of 75.40 and 56.85. Both step sizes give 11.882 Hz for the observer, inside the archived 11.9 ± 0.1 Hz band. The continuous model gives 11.8815 Hz. Starting at the shaft includes the motor and detector. The resulting 11.645 and 11.658 Hz fall outside this band.

Only the normalized observer bandwidth is verified. A separate polarity test uses a 2.5 kHz square wave and one 20 Hz current cycle. At +90 rpm and 180 ms the independent drive gives −14.14° with zero initial speed and −1.13° with our current-based speed estimate. The latter is an initialization test. Detector scaling, sample timing, cross-saturation and initial speed are unknown. Bench accuracy remains unverified.

锁相环何时滞后 45°？带宽读数来自图 22，图 8 给出磁饱和曲线。用三相绕组电流重建归一化观测器的输入，反求比例与积分增益为 75.40 和 56.85。在两个计算步长下，观测器的交点均为 11.882 Hz，符合原记录的 11.9 ± 0.1 Hz。连续模型独立计算为 11.8815 Hz。若从转轴开始测，加入电机和检波后得到 11.645 和 11.658 Hz，均在该区间外。

仅核实归一化观测器带宽。另用 2.5 kHz 方波和一个 20 Hz 电流周期判断磁极。独立模型在 +90 rpm、180 ms 时，速度初值设为零的角误差为 −14.14°，用电流估算初速后为 −1.13°。这个改动只用于排查初值影响。原机的检波增益、采样时刻、交叉饱和及速度初值未知，尚未验证台架精度。

## Tests and boundaries

Set REBUILDIEEE_EMT_STUDIO to the matching PHIL workbench installation. With Python 3, NumPy and Node.js run `python3 analyze_release.py --replay`. The command reopens each serialized circuit, checks both trace hashes and recalculates comparisons.json. The analysis counts both grids as one comparison.

* **Observer** Section IV.E and Fig. 22 define the bandwidth by 45 degrees of phase lag. At unit detector gain, H(s) = (75.4 s + 56.85) / (s² + 75.4 s + 56.85). The continuous crossing solves 75.4 ω³ − (75.4² − 56.85) ω² − 56.85² = 0. The 5 kHz trapezoidal realization predicts 11.88129 Hz. The archived absolute band of 0.1 Hz is a ReproGrid threshold. Its original registration date is unknown.
* **Signal path** In each sine project an independent shaft source imposes 1.5 mrad electrical motion. The controller reads only phase currents. Demodulate successive estimated-frame q currents with alternating polarity. With the previous estimated angle plus the normalized current innovation as input, recover the two PI gains by fitting the measured output increments. Fit input and output phasors with a constant and a trend, then interpolate phase across the bracketing tones. The shaft angle is a diagnostic and a winding-model input. It is never a controller measurement.
* **Sensitivity** At 11.9 Hz the fine-grid shaft response gives −45.626°. Holding the loop shape fixed, a scalar of 1.02124 on the inferred open loop would move the phase to −45°. This inverse estimate is not applied. Different detector conventions could explain the change. The separate shaft comparison does not establish a fault in the paper.
* **Polarity** Figs. 2, 3, 8, 11 and 12 motivate the independent drive. A 25 ms tracking interval precedes a 50 ms, 3 A bias cycle. The estimator uses 20 increments per half-cycle. The actual time stamps are unavailable. Commanded switching uses a 5 kHz triangular carrier in switch variants. Other cases use averaged bridge legs. Series voltage corrections integrate the piecewise-linear inductance in Fig. 8(a). At zero saturation the small residual difference can select the wrong pole. The test removes an assumption of the method.
* **Initialization** In the blind extension, subtract the isotropic carrier response, demodulate the resulting double-angle vector and integrate half the cross product of consecutive unit vectors. Regress its accumulated angle against time for 100 samples starting at 4 ms. Use the slope once at 24 ms. A given-speed control instead uses the exact initial speed. The independent extension uses no encoder and is not attributed to the authors. Errors are signed electrical degrees at 180 ms. The largest grid-to-grid change of that angle across the 22 polarity cases is below 0.022°.
* **Limits** The 540 V bus, magnet flux, resistance, current-loop design, carrier and estimator timing are modeling choices. The drive does not identify the bench filter, excitation sampling, exact switching delays or torque dynamics. The measured polarity windows and the 1 pu test have no archived angular tolerance.


[Paper](https://doi.org/10.1109/tpel.2019.2958101) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
