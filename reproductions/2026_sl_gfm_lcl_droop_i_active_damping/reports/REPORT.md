# Per-unit base and the two high-frequency LCL modes

Table I gives the same shunt as 1.6 mF and 0.048 pu. At the protocol’s 50 Hz these imply a 0.095493 Ω base. Cases 1 and 2 retain 60 µH. The case-3 setting of 0.5 pu gives 151.982 µH and imaginary parts of 5176.080 and 4548.864 rad/s. Using this base and line X/R = 6, all 12 Table II components meet their original tolerances.

## Experimental conditions and method

The shunt parameters printed in Table I give B_pu = ω C_SI Z_base, hence Z_base = 0.048 / (2π × 50 × 0.0016) = 0.09549297 Ω. Converting only the physical inductance omitted for case 3 gives Lg = 0.5 Z_base / (2π × 50) = 151.9818 µH. No fitted pole enters these conversions. Nominal cases retain the published physical filter and grid inductances, 32 and 60 µH respectively, and all cases retain 1.6 mF. The printed per-unit capacitor entry has two significant digits; the grid and converter inductances are printed as 0.2 and 0.1 pu. Taking each inductor pair as an alternative base yields 0.09424778 Ω and 0.10053096 Ω. The source does not identify an exact unrounded base. The original protocol adopts 50 Hz from the roughly 628 rad/s branch separation and P=0.5 pu from the pre-step operating point. The physical line uses Table I X/R=6. Three seven-state eigenvalue solves were independently checked by eliminating the two branch currents and solving the resulting port determinant. Frozen errors are ±0.12 per second for real parts and ±0.4 rad/s for imaginary parts. This calculation does not validate nonlinear switching or a hardware transient.

## Scope and open question

The authors’ unrounded base is unknown. The two alternative bases derived from the grid and converter inductors give 10/12 and 8/12 comparisons within tolerance. The protocol uses 50 Hz, consistent with the sideband separation, and assumes 0.5 pu active power. The result covers the open-loop high-frequency poles.

## 中文结果

用表 I 同列的 1.6 mF 和 0.048 pu，在协议采用的 50 Hz 下求得阻抗基值 0.095493 Ω。保持前两组的 60 µH；工况 3 的 0.5 pu 换算为 151.982 µH，两支极点虚部为 5176.080 和 4548.864 rad/s。采用该基值与线路 X/R=6，表 II 的 12 项实部、虚部均在原定容差内。

原文未给未舍入的阻抗基值。电网电感、变流器电感各自的印刷值也可用来换算，分别有 10/12、8/12 项通过。50 Hz 是原协议采用、与表中边带间隔相符的基频；有功 0.5 pu 亦沿用原协议。此结果覆盖开环高频小信号极点。

[Source paper](https://doi.org/10.1109/TIE.2026.3692859)
