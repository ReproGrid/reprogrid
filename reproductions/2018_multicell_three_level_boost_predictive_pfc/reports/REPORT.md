# Single-module boost PFC current harmonics and controller timing

Fig. 15 reports 1.97% current THD with a registered tolerance of ±0.45 percentage points. The earlier 3.123% result belongs to three modules at 2.4 kV and 15 kW. At the published one-module point of 500 V, 7.85 kW and a 1100 V DC link, immediate updates give 0.349%. A triangular-carrier edge-window model using the 3 µs execution time gives 0.519%.

## Operating conditions and independent checks

Section VII and Fig. 15 identify a single module with two switch legs, 500 V RMS, 7.85 kW and 1100 V across the two series capacitors. The model uses 550 V per capacitor, 180 µF per section, a 10 kHz device rate, 60 Hz input, a 0.6 mH predictive estimate and an illustrative quadratic interpolation from 0.8 to 0.74 mH for the physical inductor. It advances current over three PWM dwell intervals, enforces diode current continuity at zero, and updates bus energy against a power-matched resistive load. The grid and the current reference are ideal sinusoids. This isolates current-loop timing. It omits the hardware voltage-loop PI and PLL dynamics. The reported 3 µs DSP execution time is distinct from the unknown PWM latch instant. The edge-window branch averages old and new duties for commands whose triangular-carrier edge lies within that time, and uses the new command elsewhere. The 1 µs value is the simulation delay reported for Fig. 12. Centered half updates give 0.956%; a full late update is an explicit counterfactual. FFT and direct sine/cosine projection verify harmonic orders 2–40 over the last three periods of a 0.2 s model run; this is the frozen model bandwidth. Independently reading the heights of displayed harmonic bars from order 2 through 33 in Fig. 15(b) and summing their squared percentages gives approximately 1.94%. This source-spectrum cross-check is separate from the simulated THD. The package distributes only original calculations and model-generated graphics.

## Remaining scope

A full update-period delay gives 1.655%, inside the numerical band. The hardware latch timing needed for that assumption is undocumented. Voltage-loop gains, the relative sampling phase, grid-voltage harmonics and the analyzer window remain open.

## 中文结果

图 15 的实测 THD 为 1.97%，既定容差为 ±0.45 个百分点。早期对照中的 3.123% 对应三模块、2.4 kV、15 kW。改用原图的一模块、500 V、7.85 kW 和 1100 V 总母线，立即更新得到 0.349%，用 3 µs 执行时间估计三角载波边缘更新得到 0.519%。

假定所有控制更新整整延后一周期可得 1.655%，落入容差；该时序缺实物证据。电压外环增益、采样与 PWM 锁存相位、输入电压谐波及原始 FFT 窗仍待确认。

[Source paper](https://doi.org/10.1109/TPEL.2017.2780244)
