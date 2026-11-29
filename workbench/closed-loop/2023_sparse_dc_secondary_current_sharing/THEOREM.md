# Counterexample to the printed sufficient condition / 印刷充分条件反例

**English.** Theorem 1 in the University of Manchester author manuscript gives a sufficient gain bound for asymptotic stability. Under that bound, the four-node circuit below has an unstable symmetric mode. This is a method finding about this edition. The laboratory implementation and the separate Fig. 4 operating conditions require their own evidence. The PDF page numbers here include the repository title sheet. [Manchester author manuscript](https://pure.manchester.ac.uk/ws/files/292427500/Final.pdf)

**中文。** 曼彻斯特大学收录的作者稿在定理 1 给出了渐近稳定的充分增益条件。下面的四节点系统满足该条件，仍存在不稳定公共模态。结论适用于这一版的印刷定理；图 4 实际实验参数与实物需要独立验证。以下页码按作者稿 PDF 文件页码计。[作者稿](https://pure.manchester.ac.uk/ws/files/292427500/Final.pdf)

## Hypotheses and operating point / 定理假设与工作点

- Each of four PCCs has a 100 Ω resistor. The connected, undirected communication and power networks use the five edges in Eq. (12). Four line resistances are 0.25 Ω and the fifth is 0.75 Ω. Every line inductance is 2 µH. These choices satisfy Assumptions 1 and 2 on PDF pp. 3 and 5.
- With 100 V input and 48 V reference, all converters carry 0.48 A at 0.48024 duty and each is rated at 1 A. Both the converter current and duty are inside the feasible interval. The selected series resistance is 0.05 Ω. Each converter filter has Lₜ=2.64 mH and Cₜ=1.1 mF. Zero line currents and edge states give θ=0.48 A and φ=38.9856.
- Appendix C gives τᵥ=0.005 s, τθ=0.1 s, τφ=0.005 s, β=20, K=1, Kₚ=2.5, K₁=−1, K₂=−3 and K₃=2.5. All time constants and required positive gains are positive. K₁<1 and K₂<Rₜ. The printed upper bound τθ(Rₜ−K₂)(1−K₁)/(βLₜ) is 1525/132, strictly larger than 2.5. See Theorem 1 on p. 6 and the design algorithm on p. 7.
- 每个 PCC 均有阻性负荷，两个图均连通。100 Ω 负荷和 1 A 额定电流为定理允许的反例选择。W=I 使原式 (9)–(11) 与原式 (13) 的公共模态严格一致。电容、电感、直流电源、母线参考值与控制参数见第 12 页附录 C。原案例设定每节点 0.25 S，和本反例的 0.01 S 分开记录。

## Reduction and exact certificate / 公共模态和精确证书

In a symmetric perturbation, all current and voltage differences at the edges vanish. The line and communication perturbations remain zero by the R–L line equation and Eq. (9). The implementation expands each of the four common basis vectors through the full 26-state circuit equations and checks that its derivative stays in this subspace. 第 5 页式 (10) 给出 z=Kₚ(θ−i)；令 h=(1−K₁)Kₚ/β，各行按 (i,v,θ,φ) 排列。

| State derivative | Source | Matrix coefficients |
|---|---|---|
| Filter current i′ / 电感电流 | Buck branch KVL on p. 3 and Eq. (11), p. 5 | ((K₂−Rₜ−h)/Lₜ, (K₁−1)/Lₜ, h/Lₜ, K₃/Lₜ) |
| PCC voltage v′ / 母线电压 | Capacitor KCL, pp. 3 and 6 | (1/Cₜ, −Y/Cₜ, 0, 0) |
| Filtered current θ′ / 电流滤波状态 | Eq. (10), p. 5 | (1/τθ, 0, −1/τθ, 0) |
| Integral φ′ / 积分状态 | Eq. (10), p. 5 | (−Kₚ/τφ, −β/τφ, Kₚ/τφ, 0) |

```text
[-1250       -25000/33   3125/33    31250/33 ]
[ 10000/11     -100/11          0          0 ]
[       10           0        -10          0 ]
[     -500       -4000        500          0 ]
```

The characteristic polynomial multiplied by 363 has integer coefficients.

```text
363 s⁴ + 460680 s³ + 430226750 s² + 1254100625000 s + 12500000000000
```

The signs in the first column of the Routh array are +, +, −, +, +. Two sign changes prove that two roots have positive real part. They are approximately +235.895 ± j1390.529 per second. Substitution in the proposed Lyapunov block on p. 7, Eq. (18), gives a negative first diagonal entry of −2013/5075000. The bound in Theorem 1 uses τθ, whereas the denominator in Eq. (18) uses τφ.

精确 Routh 表有两次符号变化。首一多项式的第二 Hurwitz 行列式为 −7789141445000/3993，证明闭环存在不稳定模态。式 (18) 所给候选矩阵的第一个对角元也为负。公式中的 τφ 与定理上界中的 τθ 为不同参数。新的充分条件需要另行证明。

## Rerun / 复核

Run the standalone certificate with Python 3 in the folder containing this file. It uses rational arithmetic throughout and checks the invariant subspace in all 26 state equations. Exact results are also in `proof.json`.

```sh
python3 theorem_check.py
```

Open the native project in the workbench to run the independent electrical test. Four 4.8 MΩ perturbation shunts connect for 1 ms, giving a nominal 10 µA per bus. At 59–82 ms the measured currents stay within 0.337–0.630 A and the duties within 0.474–0.484. The positive-peak envelope grows at 235.53 and 235.27 per second with 2 and 1 µs steps. A subsequent saturation is outside the fit. The circuit uses averaged buck stages with a sampled feedback regulator. Its growth rates are independent checks of the exact continuous-time result.

在工作台打开 `theorem-1-rated-interior/theorem-1-rated-interior.peproj.json` 可独立复跑电路。以 59–82 ms 未限幅轨迹拟合，两个积分步长的增长率均接近解析值。工程收据、拟合范围、原稿版本摘要和精确多项式见 `proof.json`。作者稿图 4(d) 与正文均将 K₃=15 判为失稳。本反例不据此判定该图其他工况或作者硬件。
