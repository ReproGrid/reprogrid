# Circulating-current poles of two unequal LLC converters

## Source, claim and operating point

Section IV-B of the twelve-page public author manuscript attributes circulating-current stability to the zeros of each individual converter and cable series impedance immediately after Eq. (20). Its derivation assumes independent stability of the converters, a constant-current load with zero incremental current, and stable common-bus voltage. The test uses the original unequal tank and cable parameters in Table I, voltage and droop sensors in Eqs. (23)–(24) and frequency regulator in Eq. (21). The independent choices are a total load of 125/7 A, half the combined nameplate current, and κv = 2 within the gain sweep of Fig. 8. The compared experimental high-gain tests have separate project files. [Author manuscript](https://www.osti.gov/servlets/purl/2458196)

The two branches start from a consistent DC equilibrium. Each converter has a 56 V reference and a 0.5 Ω droop. The external line resistances are 0.010 and 0.012 Ω. The voltage at their shared load equals 183992/3577 V. The respective output currents are approximately 8.9460 and 8.9111 A. For each converter the fundamental-harmonic approximation in Eq. (1) fixes the switching frequency at that terminal voltage and load. Differentiating the same relation at fixed load gives the DC scaling of the full dynamic model of Eq. (2). The equivalent series inductance equals Lr in this example, consistent with the approximation given immediately above Eq. (2).

## Elimination in the printed equations

Let A = Z1 + Zc1 and B = Z2 + Zc2 denote the port and line combinations. From Eq. (17), i1 = (T1 r1 − v)/A and i2 = (T2 r2 − v)/B. With i1 + i2 = 0, the current response to either reference is

```
i1 = (T1 r1 − T2 r2)/(A+B)
v  = (B T1 r1 + A T2 r2)/(A+B).
```

Represent A and B by N1/D1 and N2/D2. The denominator shared by these source-to-output responses, besides the stable standalone Tj denominators, is N1 D2 + N2 D1. At a zero of N1 alone, it generally remains nonzero. The same applies to N2. Coincident zeros need separate cancellation analysis.

At κv = 2, each local numerator (degree 12) has two right-half-plane roots. Its denominator is the product of a stable single-converter reference denominator, a stable droop filter and the open port resonator of Eq. (4), whose poles lie on the imaginary axis. Thus no local right-half-plane root cancels. The degree-23 sum numerator has strictly zero right-half-plane roots and both degree-seven single-converter reference denominators are Hurwitz. The corresponding common-bus response and differential current response are stable. The local-root criterion predicts the opposite current verdict for these unequal converters.

## Independent arithmetic and electrical checks

Run `python3 theorem_check.py --check` in the extracted directory. The standard-library script bounds π by alternating Machin sums, encloses each simple high-frequency branch of Eq. (1) by bisection and encloses all polynomial and Routh calculations with directed rounding on a rational grid. The signs in every first column are strict. Poles and zeros are counted including multiplicity. The controller gain, energy-storage parameters and calibration are available as ordinary source expressions. The proof file includes all pivot enclosures.

Each electrical project includes two input full bridges, physical resonant capacitors and inductors, magnetizing branches, 5:1 transformers, rectifier bridges, filter capacitors and individual series R–L cables. Terminal-voltage and branch-current measurements feed the sensors, droop and local feedback. The native 10 and 5 ns integration runs keep the controller clock at 10 ns. The pre-event window follows 6 ms at the low gain. A pulse excites reference 1 alone. At κv = 2 the measured filtered current difference stays small over the finite 3 ms window. The pole count is established by the algebraic certificate.

At the original high gains the current difference grows in both circuits. Frequency control produces a principal component at 23.5/23.6 kHz and charge control produces 18.2/18.2 kHz. These miss both original targets at the registered ±0.4 kHz tolerance. The gate sampling, protection bounds, winding loss, diode drops and compensation delay in the source hardware are unavailable. The result targets the algebraic test for unequal branches and leaves the original hardware observations and proposed common-reference controller open.

## 中文

作者稿第 4 页先假设两台单机稳定、负荷为恒流且没有增量电流扰动，并要求母线电压稳定。式 (20) 后判断单支变换器与电缆串联阻抗的零点决定环流稳定性。按表 I 不等 LLC 元件、两套不同线缆及式 (21)–(24) 原控制器，在原图增益扫描范围内取 κv=2、负荷取总额定电流的一半。工作点同时满足两台 56 V 参考、0.5 Ω 下垂、实际线损和公共节点电流平衡。Eq. (1) 的下降支决定工作频率，微分后为 Eq. (2) 标定直流增益，等效电感取原文近似 Le=Lr。

独立消元得到 i1=(T1 r1−T2 r2)/(A+B)。单支阻抗 A、B 分别写成 N1/D1、N2/D2 后，环流响应决定于 N1 D2+N2 D1。每支的 12 阶分子各有两个右半平面零点，实际 23 阶互联多项式与两个 7 阶单机参考分母均为 Hurwitz。该工况下，局部判据与由电路方程直接得到的母线和环流响应给出不同结论。标准库脚本保留逐运算的有理区间和每个 Routh 首列元素的严格符号。

开关工程同时重建了两台全桥、谐振腔、励磁支路、变压器、整流、电容及不相同的馈线。以原高增益运行时能观察到环流增长，但在 10 和 5 ns 两个步长下，调频与电荷控制的主频都超出原登记容差。数学反例仅覆盖作者稿第 IV-B 节的小信号判据，原硬件结果和共参考均流策略仍需专门核验。
