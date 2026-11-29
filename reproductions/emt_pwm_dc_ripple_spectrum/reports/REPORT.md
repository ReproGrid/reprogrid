# Theoretical Harmonic Spectra of PWM Waveforms Including DC Bus Voltage Ripple—Application to a Low-Capacitance Modular Multilevel Converter

[Paper](https://doi.org/10.1109/tpel.2020.2974156)

Independent numerical study of DC-side voltage (p.u.), Switch node voltage (p.u.). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖母线纹波与半桥 PWM 边带。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| flat_DC_and_fundamental | Eq. (2) and Fig. 2(a), PDF p.3–4 | [0.5, 0.425] | [0.5, 0.42492968] | 0.0007 | published model, equation, switching state or table-derived check |
| third_ripple_baseband | Eq. (8b) and Fig. 2(b), PDF p.4 | [0.053125, 0.125, 0.053125] | [0.053196472, 0.12468545, 0.053243712] | 0.0008 | published model, equation, switching state or table-derived check |
| fourth_ripple_baseband | Eq. (8b) and Fig. 2(c), PDF p.4 | [0.053125, 0.125, 0.053125] | [0.052776604, 0.12514529, 0.053132165] | 0.0008 | published model, equation, switching state or table-derived check |
| Eq7_fourier_coefficients | Eqs. (4), (6)–(8) and Fig. 4, PDF p.3–5 | [0.5, 0.425, 1.6114685e-16, 3.8718562e-17, 4.8744479e-17, 1.8042915e-16, 6.6378471e-17, 1.2587889e-16, 0.12192753, 1.6626345e-16, 0.38298435, 3.1561502e-16, 0.12192753, 0.14341594, 0.14341594, 0.5, 0.425, 0.053125, 0.125, 0.053125, 2.0675954e-16, 1.1279136e-16, 1.6000508e-16, 0.12192753, 0.014638922, 0.38298435, 0.014638922, 0.12192753, 0.14341594, 0.14341594, 0.5, 0.425, 1.5924274e-16, 0.053125, 0.125, 0.053125, 9.3111791e-17, 1.486106e-16, 0.13717765, 1.8404119e-16, 0.38418839, 3.0874624e-16, 0.13717765, 0.13456724, 0.13456724, 0.54871393, 0.57537423, 0.10264237, 0.0225, 4.0954106e-17, 0.0225, 0.05, 0.0225, 0.1259818, 0.038940741, 0.34942031, 0.038940741, 0.1259818, 0.12876979, 0.12876979] | [0.5, 0.42492968, 7.7522363e-05, 0.00031443183, 0.00015267566, 2.1917985e-05, 9.6761387e-07, 0.00020138876, 0.12171254, 0.00016945757, 0.38303101, 0.00010709184, 0.12173828, 0.14358738, 0.14357077, 0.4999607, 0.42495845, 0.053196472, 0.12468545, 0.053243712, 2.4224271e-05, 4.623369e-05, 0.00018040458, 0.12170518, 0.014758148, 0.38300059, 0.014495798, 0.12177334, 0.14359788, 0.14352639, 0.50001908, 0.42489311, 8.7091707e-05, 0.052776604, 0.12514529, 0.053132165, 1.0622409e-05, 0.00023664547, 0.1369485, 0.00020638792, 0.38427079, 9.3703713e-05, 0.13693231, 0.13474792, 0.13477967, 0.54863072, 0.57507132, 0.10251603, 0.022557155, 2.3087537e-05, 0.022462317, 0.049984052, 0.02250393, 0.12594171, 0.038955984, 0.34976697, 0.039155382, 0.12592595, 0.12889346, 0.12890478] | 0.0017 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Use the exact normalized ripple magnitude, modulation index and carrier ratio printed for Figs. 2 and 4. For the normalized source, set 1 p.u. to 1 V and choose the 50 Hz reference.
- The circuit is the actual Fig. 1 half bridge with independent DC plus series AC components supplying the rippled bus. A passive 10 Ω terminal resistor only gives a current path.
- Measure one steady periodic cycle. The double Fourier coefficients are integrated independently with the full complex conjugate symmetry. The MMC arm-current loop and module capacitances belong to the later section and are not implicit in this fixture.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (160000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

为每个 DC 电压分量指定原文幅值和相角。后续整机 MMC 环流反馈、未公开设备数据和误差不包含在半桥模型内。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for pwm dc ripple spectrum. DC-side voltage (p.u.); Switch node voltage (p.u.) against Time (ms).](../figures/model_response.png)

母线纹波与半桥 PWM 边带的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
