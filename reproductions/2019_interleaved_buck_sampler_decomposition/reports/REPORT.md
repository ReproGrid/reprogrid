# Timing and modal-frequency definitions in an interleaved buck converter

The accepted manuscript of *Modeling Phase Interactions in the Dual-Interleaved Buck Converter Using Sampler Decomposition* gives the interphase transformer circuit and the staggered samplers in Figs. 2–3 (PDF p. 3), the component values and computation delay in Table I (p. 4), and the interleaved high pole 0.180 ± j0.872 in Table II (p. 5). Fig. 7(a), p. 6, specifies the 400 V / 1.8 Ω operating point and the 10–90% step-response design target.

## Model and original comparisons

Each winding obeys the shared output-inductor and capacitor network. Source self/mutual inductance is 185.4/184.4 µH, output inductance 5.4 µH, series resistance 0.029 Ω and output capacitance 26 µF. The two current samples are half a 75 kHz switching period apart. Each duty is applied after its own computation delay, T/2 at the source setting. The backward-Euler PI interpretation uses Kp = 50T and Ki = 50; it gives the printed PI zero at 0.5. We use the matrix exponential between events and calculate the eigenvalues of the resulting one-period state update.

| Registered quantity | Source | Nominal model | Frozen absolute tolerance |
|---|---:|---:|---:|
| Low oscillation frequency | 1160 Hz | 1163.85 Hz | 25 Hz |
| High oscillation frequency | 16400 Hz | 15908.60 Hz | 300 Hz |
| 15 A step, 10–90% rise | 500 µs design target | 453.33 µs | 55 µs |

For a discrete pole z, its damped frequency is |arg z|/(2πT). Its undamped natural frequency is |log z|/(2πT). The tabulated pole yields 16.320 and 16.379 kHz respectively. For the independently evaluated nominal pole, the same definitions yield 15.909 and 15.949 kHz. The choice of frequency definition alone leaves the high-mode result below the registered lower limit, 16.1 kHz.

## Timing and component sensitivity

At the source capacitance the maximum damped high-mode frequency on the 0.05T–0.95T delay grid (step 0.01T) is about 16.010 kHz. Using the quoted complex pole as two constraints gives a conditional delay of 0.45066T and capacitance of 24.386 µF. Two quantities excluded from that fit are then 1165.76 Hz for the low mode and 493.33 µs for rise time; both enter their original bands. Using the fitted complex pole and its printed frequency as independent validation would count the same information twice.

The source explicitly specifies T/2 and 26 µF. The fit does not establish a different delay or measured capacitance in the experiment. The original high-mode mismatch remains open. The model covers the averaged circuit and the two sampler clocks at this operating point.

## 中文说明

表 II 工况为 400 V、1.8 Ω。保持表 I 的 26 µF 和半周期计算延时，低频模态及电流上升时间通过原容差，高频模态为 15.909 kHz，低于原门限 16.1 kHz。把阻尼振荡频率换算为自然频率仍只有 15.949 kHz。按原定义在 0.05T 至 0.95T 之间逐点扫描延时，扫描最高约 16.010 kHz。用表列复极点反求两项参数，可得 0.45066T 与 24.386 µF；未参与拟合的低频和上升时间分别为 1165.76 Hz、493.33 µs。尚需实测电容、实际更新时刻或未舍入的模型参数，才能判定差异来源。
