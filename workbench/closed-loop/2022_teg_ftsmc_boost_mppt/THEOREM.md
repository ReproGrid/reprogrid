# Does the printed sliding surface pass through maximum power?

## Claim and source

The accepted manuscript identifies a maximum-power point by the first current derivative of source power in Eqs. (14)–(15). Equations (26)–(27) introduce a second derivative with respect to current and assert that the resulting surface vanishes at maximum power. These pages are 5–6 of the ten-page PDF. Page 7 gives the 80 °C electrical example. [UTS author manuscript](https://opus.lib.uts.edu.au/handle/10453/155653)

## Exact test

Hold temperature constant. Write the positive open-circuit emf as E and the positive internal resistance as R. For source current i, the terminal voltage is E − Ri and the power is P(i) = Ei − Ri². This quadratic has its unique maximum at i* = E/(2R). At that point the first current derivative is zero and the second is −2R.

Take p = 5 and q = 3, two distinct primes in the printed range. The real cube root is well defined for negative arguments. Equation (26) reduces to

```
S(i) = E − 2Ri − (2R)^(5/3)/β.
S(i*) = −(2R)^(5/3)/β < 0  for every finite β > 0.
```

For β = 8, the strict arithmetic check cubes the defining equation. At a zero of S one must have β³(E − 2Ri)³ − (2R)⁵ = 0. At the MPP the exact residual is −(54/5)⁵. The executable proves the unique surface zero lies in the physical current interval and verifies P(i*) − P(i) = R(i − i*)² at a rational endpoint enclosing it. The named example uses E = 84/5 V and R = 27/5 Ω. The two currents lie near 1.55556 A and 0.94481 A. Finite-precision arithmetic enters only the display of the numerical example.

## Circuit checks and scope

Two independent averaged Boost projects hold either the power-gradient zero or the printed surface zero against 39 Ω. Both duties lie strictly between zero and one. A third project measures the array power while sweeping its operating current. The switched sensitivities use the printed component values and shared-carrier averages. The exact result is independent of converter ripple and of the implementation of the reaching law. The claimed coincidence in Eqs. (26)–(27) fails for the real spatial derivatives used there. The FPGA implementation, any controller based on a time derivative, and the experimental efficiency require separate evidence.

## 中文核查

作者稿先用功率对电流的一阶导数定义最大功率点，在式 (26)–(27) 又引入功率对电流的二阶导数，并称该滑模面在最大功率点为零。按式 (22) 的线性热电源，功率为 Ei − Ri²，曲率恒为 −2R。取原允许的不同素数 p=5、q=3，负数的实立方根存在。对任意有限正 β，在 i*=E/(2R) 处都有 S(i*)=−(2R)^(5/3)/β<0。

80 °C 例中单片匹配电压为 2.8 V，单片内阻为 5.4 Ω。三串三并给出 E=16.8 V、R=5.4 Ω。独立示例 β=8 时，真最大功率为 13.06667 W，理想维持式 (26) 滑模面时为 11.05242 W。有理数运算和二分区间证明二者严格分离。两种工作点都能在 39 Ω 负载的平均 Boost 电路中以有效占空比维持。

这项证据定位于作者稿的空间导数公式。式 (28) 改用时间导数时需要验证不同的控制律。实机的滤波与采样、β 和指数以及 FPGA 固件尚未公开，现有证据无法核实硬件追踪效率。

## Recompute

Run `python3 theorem_check.py` with `proof.json` adjacent. The proof uses the Python standard library. Open the listed projects in PHIL for the electrical trajectories. The receipt documents the time-step comparison for each project.
