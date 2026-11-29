# Observer bandwidth under forward Euler sampling

The accepted manuscript of *Model-Free Predictive Current Control of SPMSM Drives Using Extended State Observer* specifies a 100 Hz design setting in Section IV. Equation (21) on p. 5 prints β₁ = −2√2πfᵦ and β₂ = −2πfᵦ². Equation (26) updates both observer states with forward Euler. Table II on p. 6 gives 100 µs and 5.7 mH. The registered bandwidth comparison uses the half-power convention.

| Original comparison | Reference | Recalculation | Frozen absolute tolerance |
| --- | ---: | ---: | ---: |
| Inverse inductance, discussion introducing Fig. 6 | 175 H⁻¹ | 175.439 H⁻¹ | 2 H⁻¹ |
| Continuous disturbance-estimate half-power bandwidth using Eq. (21) | 100 Hz | 12.219 Hz | 2 Hz |

## Sampled operating condition

For the isolated disturbance channel hold the input-gain estimate fixed and cancel the known axis coupling. Write e for the estimated minus actual current and u for a perturbation of the true lumped disturbance. The small-signal states obey e′ = β₁e + F̂ − u and F̂′ = β₂e. With a = −β₁ and b = −β₂ this gives H(s) = b/(s²+as+b). The Euler form uses s = (z−1)/T with z evaluated on the unit circle.

At 100 µs the cutoff changes to **12.274 Hz**. Direct sinusoidal excitation of the two-state recurrence at 100 Hz independently returns −20.12 dB. The 98–102 Hz acceptance band is missed in both the continuous and sampled calculations. With β₁ fixed, the magnitude of β₂ would need a factor of 5.898–6.128 at the tabulated sample period to enter that band. This last interval is a conditional inverse calculation. The actual coefficients programmed into the control board and the measured disturbance-channel frequency response remain unavailable.

The analytical and time-domain calculations use the same small-signal assumptions. Agreement between them checks the implementation. Fig. 6 concerns an inductance estimate; its steady value alone cannot identify this disturbance-channel bandwidth.

## 中文说明

表 II 的电感为 5.7 mH，对应逆值 175.439 H⁻¹，落在 175 ± 2 H⁻¹ 内。按式 (21) 的系数，扰动至扰动估计通道的连续半功率带宽为 12.219 Hz。按式 (26) 以 100 µs 步长前向欧拉更新，结果为 12.274 Hz，仍超出 100 ± 2 Hz。保持第一个系数不动，第二个系数的绝对值乘以 5.898–6.128 才能在该采样周期进入原容差。这个区间属于反算；原机固件系数和扫频测量仍缺。

[Paper DOI](https://doi.org/10.1109/TIE.2021.3095816)
