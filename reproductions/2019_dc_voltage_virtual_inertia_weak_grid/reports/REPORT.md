# Weak-grid virtual inertia · Current coefficient correction

[Paper](https://doi.org/10.1109/TPEL.2018.2885513) · [Source comparisons](../results/source_comparisons.json) · [Independent check](../src/current_check.py) · [Protocol](../configs/protocol.json)

## What changed

We found a unit error in our [earlier model](https://github.com/ReproGrid/reprogrid/blob/eebfda8f23da766d4500e0ae64d95cc476ed1b1a/reproductions/2019_dc_voltage_virtual_inertia_weak_grid/src/model.py#L25). Both calculation paths used the number for total inductance in henries where Eq. (13) requires the d-axis current coefficient in amperes. The two paths agreed because they shared that substitution. They now take a separate current argument. **Both source comparisons are unresolved.**

The accepted manuscript describes the current as rated in the paragraph after Eq. (10). Under balanced unity power factor, Table I implies a phase peak of 1,000 / (1.5 × 155) = 4.301 A. We check both signs. The ideal capacitor-only DC side in Fig. 2 motivates a separate unloaded case at zero current. Neither the current used for Fig. 14 nor its sign is independently confirmed.

| Eq. (13) coefficient | Gain margin | Phase margin | Reading |
|---|---:|---:|---|
| Fig. 14 | 4.350 dB | 34.100° | Source |
| +4.301 A | 3.628 dB | 28.009° | Positive rated interpretation |
| −4.301 A | 5.023 dB | 39.698° | Reversed sign |
| 0 A | 4.346 dB | 34.056° | Lossless no-load hypothesis |
| 0.007 A | 4.345 dB | 34.047° | Numerical effect of the old substitution |

![Loop spectrum and current sensitivity](../figures/result.png)

The original script requires absolute errors below 0.20 dB and 1° together. A later review also lists 0.08 dB and 0.20° without a confirmed preregistration date. Both sets belong to the reproduction project. Across a 301-point scan within the two signed ratings, each coordinate decreases with current. Solving for the joint band gives approximately −0.772 to +0.699 A. The narrower review band corresponds to about −0.179 to +0.115 A. Solving each printed target separately gives −0.023 and −0.032 A. These are sensitivity calculations. They do not identify the actual operating point.

## Check and limits

The main spectra use the no-load hypothesis. Each of four coefficient cases has a five-equation nodal solve, a transfer-block calculation and a polynomial calculation. The residual compares the three responses at 1,201 frequencies between 10 Hz and 10 kHz. The comparison table uses direct crossing solves. The original logarithmic interpolation is retained in the summary for comparison. Read the unity and negative-real crossings within the plotted frequency band only. The six archived numerical checks include the conditional no-load calculation and do not count toward source matches.

The model retains the Eq. (9) lag and the d-axis cascade of Eq. (12). It does not validate the omitted return coupling, digital implementation, switching limits or hardware. None of these results establishes a failure of the proposed controller.

## 中文更正

旧版两个计算分支都把总电感的数值 0.007 代入了式 (13) 的电流系数，所以两者互相吻合也未发现量纲问题。现将电感与电流分开。式 (10) 后的文字称该量为额定电流。按表 I 的 1 kVA、155 V 相峰值与单位功率因数推算，正负两个方向都不能重现图 14 的两项裕度。按图 2 无损空载假设取 0 A 时，两项数值均落入误差带。尚缺绘图时实际使用的电流及其方向，原先的两项相符改为两项待确认。未据此判定论文方法有误。

原脚本要求两项绝对误差同时小于 0.20 dB 和 1°。后续复核的 0.08 dB 和 0.20° 未确认预设时间，两套门槛均来自复现项目。分别反求图中增益与相位得到约 −0.023 和 −0.032 A，只说明敏感性。主频响图采用空载假设，硬件与全耦合电路未验收。
