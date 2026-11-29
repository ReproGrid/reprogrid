# Recovering capacitor temperature from damage

## Source and conditions

The Aalborg University public author manuscript defines lifetime L in Eq. (4), normalized cumulative damage D in Eqs. (6)–(7), and an equivalent hot-spot temperature in Eq. (10). Table I gives L0 = 5000 h at T0 = 105 °C for the 450 V electrolytic capacitor. The text gives p1 = 4 and p2 approximately 10 °C. For a constant stress choose p2 = 10 °C and q = 2. The exponent is positive, nonlinear, and allowed in Eq. (6). The voltage remains at V0 in both profiles. Each duration is 500 h. [Public author manuscript](https://vbn.aau.dk/ws/files/288373282/ASD.pdf)

## Single-stage check

At 85 °C the printed lifetime law gives 20,000 h. At 95 °C it gives 10,000 h. Each exposure stays below its lifetime. Under Eq. (7) their accumulated damages are exactly (500/20000)² = 1/1600 and (500/10000)² = 1/400. An equivalent temperature for a constant-temperature history must recover that temperature over the same exposure. The warm case is 10 °C hotter.

For the two histories, the positive arguments of the natural logarithm in Eq. (10) have ratio four. All time, voltage and logarithm-argument normalizations common to both cases cancel. The predicted warm-minus-cold change equals −10 ln(4) °C. A rational enclosure of the positive series for ln(2) places it strictly between −13.863 and −13.862 °C. Both separate logarithm arguments are also below one, so the expression predicts temperatures above the 105 °C rating in both examples.

A second check avoids selecting an exponent that applies to different stresses. Hold the same 85 °C, voltage and q fixed and compare 500 and 1000 h. The two recorded damages again have ratio four, and Eq. (10) again predicts a nonzero temperature change. Both exposures were at exactly the same temperature.

For a fixed q and a known duration t, direct rearrangement of Eqs. (4) and (6) instead gives

```
L_eff = t / D^(1/q)
T_eq = T0 - p2 log2[(L_eff/L0) (V/V0)^p1].
```

Multiple exposure stages with changing q require an explicit rule for transferring accumulated damage. The prior duration in Eq. (9) may denote an equivalent elapsed duration that already includes earlier stages. The strict counterexample above uses only one stage. It does not assess the measured capacitor lives or the Monte Carlo implementation.

## Electrical evidence and experimental labels

Three-phase diode rectification, two 1.25 mH chokes and four individually wired 680 µF electrolytics implement the standard configuration. The slim configuration replaces the chokes and four capacitors with a single 30 µF film capacitor. Each drives a three-leg inverter, a physical induction machine and a dynamometer. The manuscript gives no motor equivalent circuit or control firmware. The replacement motor uses the documented parameters in the protocol. An independent power loop requests 5 kW at an assumed 1400 r/min. This separate experiment tests electrical ripple and supplies no additional evidence for the sign of the inverse.

The source thermography images in Fig. 10 correspond to a balanced grid (8 °C rise), 3% phase-A magnitude unbalance (15 °C), and 3% phase-C angle unbalance (18 °C). An earlier comparison registry assigned all three labels to magnitude-unbalance percentages. The source figure labels and thermal measurement types have been recorded explicitly in the protocol. The estimated per-capacitor hot-spot rises and the infrared case rises have separate meanings. This package registers no matching original thermal measurement or absolute life.

## 中文

作者稿式 (4) 给出寿命，式 (6)–(7) 将运行时长对寿命的比值按正指数变换为损伤，式 (10) 称能由损伤反求等效热点温度。按表 I 电解电容 450 V、5000 h、105 °C，选 p2=10 °C、q=2，两组相同时长 500 h。85 °C 的寿命是 20000 h、损伤为 1/1600；95 °C 的寿命是 10000 h、损伤为 1/400。式 (10) 却将实际 +10 °C 的变化映为 −10 ln(4) °C。两历史的对数自变量之比为 4，共同的单位换算会抵消。严格有理区间给出 −13.863 到 −13.862 °C。

另令温度、应力、指数完全相同，只把时长从 500 h 改为 1000 h，式 (10) 仍给出同样的非零温差。若已知时长、且 q 固定，用 t/D^(1/q) 得到恒定等效寿命后，再按式 (4) 的二为底反解即可还原温度。多段历史要求明确带入此前累计损伤的等效时长，现有单段检验不对式 (9) 的两种时长口径作判决。

独立电路对照覆盖六个 5 kW 工况，分别使用标准和薄膜滤波，包含实际三相二极管整流、逆变、电机、测功机及功率闭环。原驱动的电机参数与控制器缺失，统一使用明示的替代实现。图 10 原三幅热像依次是平衡、幅值不平衡 3%、相位不平衡 3%，测得的是壳体温升。仿真中估计的是内部热点温升，原 B1 寿命未获核实。

## Recompute

Run `python3 theorem_check.py --check` alongside the certificate. The calculation uses the Python standard library. The native workbench projects and receipts provide the electrical trajectories independently of the mathematical check.
