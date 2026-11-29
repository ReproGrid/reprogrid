# PCC operating voltage in a single-phase weak-grid PLL

Table I gives a 110 V RMS grid source and 20 A peak current at zero power-factor angle. Fig. 7 senses the PCC. At 9 and 11 mH the PCC peaks are 144.922 and 139.367 V, giving first crossovers of 145.651 and 117.477 Hz. Both agree with the 146 and 116 Hz Fig. 14 labels within the frozen ±5 Hz.

## Experimental conditions and method

In a PCC-aligned frame the current has zero quadrature component. The source phasor equals the PCC voltage minus jωLgI, with known source magnitude, so the PCC magnitude is the square root of the source magnitude squared minus the inductive voltage drop squared. No source output is used to choose this voltage. The PLL perturbation gain and return ratio are recalculated about this equilibrium. A nodal solve provides an independent check of the LCL port reduction. We locate the lowest unit-magnitude crossing on 0.01–2000 Hz and sweep 8–12 mH. Phase margins of +3.64° and −7.98° give the two local stability directions illustrated by Fig. 14. High-frequency delay modes and hardware faults fall outside this scope.

## Scope and open question

The earlier model used the grid-source peak for both PLL operating points, giving 121.640 Hz at 11 mH. This package covers unshaped low-frequency small-signal crossings; measured losses, ADC and PWM timing remain unverified.

## 中文结果

表 I 的 110 V 是电网电源有效值。图 7 的 PLL 测量并网点，20 A 峰值电流与该点电压同相。9/11 mH 的并网点峰值分别为 144.922/139.367 V，首次交越为 145.651/117.477 Hz，两项均在图 14 的 146/116 Hz 与既定 ±5 Hz 内。

此前直接将电源峰值用于两项 PLL 工况，11 mH 对应 121.640 Hz。此次核验涵盖未整形低频小信号交越；实机损耗、ADC 和 PWM 时序仍未验证。

[Source paper](https://doi.org/10.1109/TIE.2021.3112989)
