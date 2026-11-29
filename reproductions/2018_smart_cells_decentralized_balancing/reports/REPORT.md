# Phase alignment and switching ripple in a three-cell battery

The initial phase traces start near 0°, 20° and 111°. At 20 kHz with three series 100 µH inductors, the calculated ripple is 105.06 mA RMS and 43.90 mV peak-to-peak, falling to 25.94 mA and 5.77 mV at the reported final phases. All four Fig. 7 values (103/43 and 26/6) meet the original ±4 mA and ±2 mV tolerances.

## Operating conditions and independent checks

We read the initial phases independently from the lower axes of Fig. 7, before controller activation at 1 ms. The finals 28.6°, −71.8° and 231.3° are the figure legend values. Applying each angle as a PWM phase advance is consistent with the switching-edge sequence in the upper current inset. As a separate source check, the two current insets were calibrated against 0.1 A tick spacing and averaged over their two 50 µs periods, subtracting each time mean. Their RMS ripple reads 102.86 and 25.23 mA. These source-signal statistics are separate from the model comparison. The three capacities 0.75, 1.20 and 3.00 Ah, divided by the stated base of 4.00 Ah, set the duty ratios. A 4.19 V ideal source per cell feeds 300 µH in series and a 54.7 µF capacitor in parallel with 4.8 Ω. One model sums 1500 harmonics; the other solves the exact affine state transition of each switch interval. Both use phases read from the independent plot and the same physical hardware data. No ripple target was used to choose a parameter.

## Remaining scope

The source describes simultaneous cell startup, while its plotted PWM phases are offset. Coincident rising edges give only 84.76 mA and 33.23 mV. This release covers the two ripple conditions. Intermediate online phase convergence and hardware battery balancing remain open.

## 中文结果

三条相位轨迹从约 0°、20°、111° 起步。用该相位、20 kHz 和三节串联的 100 µH 电感，初始纹波为 105.06 mA RMS、43.90 mV 峰峰值；终态为 25.94 mA、5.77 mV。原文 103/43 和 26/6 四项均在既定 ±4 mA、±2 mV 内。

原文描述三节电池同时开启，图中三路 PWM 相位有偏移。同沿假设仅得到 84.76 mA、33.23 mV。本包验证两个相位工况的纹波，在线相位收敛过程和实验电池均衡未纳入。

[Source paper](https://doi.org/10.1109/TPEL.2017.2664922)
