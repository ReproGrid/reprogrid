# Sequence-Impedance-Based Stability Comparison Between VSGs and Traditional Grid-Connected Inverters

[Paper DOI](https://doi.org/10.1109/TPEL.2018.2841371)

原 VSG、PLL 网连阻抗和数字更新，按读回频响的频点计算。

源幅值、相位各按自己的容差，弱网变化另列。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| vsg 20 Hz db | Figs. 2–3 | -10.947523 | -11.020742 | db | 1.1 | 缺参基准 |
| vsg 40 Hz db | Figs. 2–3 | -4.133393 | -4.5335356 | db | 1.1 | 缺参基准 |
| vsg 45 Hz db | Figs. 2–3 | 3.1256109 | 2.924907 | db | 1.1 | 缺参基准 |
| vsg 55 Hz db | Figs. 2–3 | 2.6485922 | 2.7662414 | db | 1.1 | 缺参基准 |
| vsg 60 Hz db | Figs. 2–3 | -0.75945722 | -0.57506807 | db | 1.1 | 缺参基准 |
| vsg 100 Hz db | Figs. 2–3 | 5.3684093 | 5.3238106 | db | 1.1 | 缺参基准 |
| vsg 300 Hz db | Figs. 2–3 | 15.073509 | 15.046048 | db | 1.1 | 缺参基准 |
| vsg 1000 Hz db | Figs. 2–3 | 25.517727 | 25.506035 | db | 1.1 | 缺参基准 |
| vsg 3000 Hz db | Figs. 2–3 | 35.073533 | 35.048451 | db | 1.1 | 缺参基准 |
| vsg 20 Hz deg | Figs. 2–3 | 97.955209 | 96.986111 | deg | 6 | 缺参基准 |
| vsg 40 Hz deg | Figs. 2–3 | 142.60678 | 142.95035 | deg | 6 | 缺参基准 |
| vsg 45 Hz deg | Figs. 2–3 | 169.38946 | 170.80318 | deg | 6 | 缺参基准 |
| vsg 55 Hz deg | Figs. 2–3 | 26.633595 | 28.275151 | deg | 6 | 缺参基准 |
| vsg 60 Hz deg | Figs. 2–3 | 58.938962 | 59.265441 | deg | 6 | 缺参基准 |
| vsg 100 Hz deg | Figs. 2–3 | 89.776181 | 89.770347 | deg | 6 | 缺参基准 |
| vsg 300 Hz deg | Figs. 2–3 | 90.16565 | 90.008011 | deg | 6 | 缺参基准 |
| vsg 1000 Hz deg | Figs. 2–3 | 90.16565 | 90.000527 | deg | 6 | 缺参基准 |
| vsg 3000 Hz deg | Figs. 2–3 | 90.16565 | 89.999979 | deg | 6 | 缺参基准 |
| tgci 20 Hz db | Figs. 2–3 | 36.174434 | 36.322656 | db | 1.1 | 缺参基准 |
| tgci 40 Hz db | Figs. 2–3 | 27.700287 | 27.761239 | db | 1.1 | 缺参基准 |
| tgci 45 Hz db | Figs. 2–3 | 27.675933 | 27.641672 | db | 1.1 | 缺参基准 |
| tgci 55 Hz db | Figs. 2–3 | 27.555023 | 27.612416 | db | 1.1 | 缺参基准 |
| tgci 60 Hz db | Figs. 2–3 | 27.744827 | 27.713227 | db | 1.1 | 缺参基准 |
| tgci 100 Hz db | Figs. 2–3 | 40.142237 | 40.363132 | db | 1.1 | 缺参基准 |
| tgci 300 Hz db | Figs. 2–3 | 34.160998 | 34.173099 | db | 1.1 | 缺参基准 |
| tgci 1000 Hz db | Figs. 2–3 | 23.763314 | 23.699623 | db | 1.1 | 缺参基准 |
| tgci 3000 Hz db | Figs. 2–3 | 30.048495 | 29.977607 | db | 1.1 | 缺参基准 |
| tgci 20 Hz deg | Figs. 2–3 | 102.92173 | 102.98469 | deg | 6 | 缺参基准 |
| tgci 40 Hz deg | Figs. 2–3 | 141.21877 | 140.79303 | deg | 6 | 缺参基准 |
| tgci 45 Hz deg | Figs. 2–3 | 170.74371 | 170.35828 | deg | 6 | 缺参基准 |
| tgci 55 Hz deg | Figs. 2–3 | -170.04522 | -170.38854 | deg | 6 | 缺参基准 |
| tgci 60 Hz deg | Figs. 2–3 | -140.48649 | -141.03568 | deg | 6 | 缺参基准 |
| tgci 100 Hz deg | Figs. 2–3 | -105.24275 | -106.01305 | deg | 6 | 缺参基准 |
| tgci 300 Hz deg | Figs. 2–3 | -117.67022 | -121.65433 | deg | 6 | 缺参基准 |
| tgci 1000 Hz deg | Figs. 2–3 | -13.592399 | -15.200151 | deg | 6 | 缺参基准 |
| tgci 3000 Hz deg | Figs. 2–3 | 69.902865 | 69.307641 | deg | 6 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 测量系统的离散窗和台架内环细节不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
