# Closed-loop workbench study

With two assumed pole pairs and unsaturated Table I inductances, the standstill average bridge gives 8.9932 N·m at the limiting weight, within 9.02 ± 0.08 N·m. An independent projection solver corroborates it. At three times the weight the sampled current peaks at 18.083 A. The six-switch bridge at the limiting weight gives 8.8318 N·m, or 8.8795 N·m at half step, outside tolerance.

Numerical flux maps, pole-pair count, dead-time compensation and angle sampling remain unavailable. Cases cover two to four pole pairs, alternative inductance and half/rated speeds. Eq. (11) uses a local tangent and the paper acknowledges its softening; these checks do not resolve prototype behavior.

在假设两对极、采用表 I 未饱和电感时，静止平均桥在临界权重下得到 8.9932 N·m，满足 9.02 ± 0.08 N·m；独立投影求解复核。三倍权重时采样峰值 18.083 A。六开关桥在临界权重下的 8.8318 N·m、半步长 8.8795 N·m 均超差。

原磁链数表、对极数、死区补偿和转子角采样细节缺失。已扫 2–4 对极、不同电感、半速和额定速度。式 (11) 为局部切线，原文也描述其软化效果；这组结果不能否定台架表现。

Table I 400 V, 12 kHz, 18 A, 9.02 N m IPMSM. Active-set minimum-current QP, voltage hexagon, torque epigraph, current tangent, positive d limit and one-sample actuation delay. Average and six-MOSFET drive; 300 ns dead time on physical PWM.

[Paper](https://doi.org/10.1109/tie.2023.3308132) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
