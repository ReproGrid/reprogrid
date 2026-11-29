# Synchronverter-Enabled DC Power Sharing Approach for LVDC Microgrids

[Paper DOI](https://doi.org/10.1109/TPEL.2016.2632441)

两台升压变流器按原文连接并保留各自的线路参数。Case I 图中的初始电流约 1 A，据此估计初始总功率 800 W。该点用于建立工况，验收表使用后续阶跃。

首段约 4 A 电流增量解释了约 0.6 Hz 下降。原文把这个增量写成 5 A，按其 0.15 Hz/A 系数相乘应为 0.75 Hz。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 变流器 1 电流 1.47–1.6 s | Fig. 6 | 4.9461028 | 4.923042 | A | 0.3 | 缺参基准 |
| 变流器 1 电流 2.28–2.43 s | Fig. 6 | 7.433665 | 7.3281235 | A | 0.3 | 缺参基准 |
| 变流器 1 虚拟频率 0.5–0.64 s | Fig. 8 | 49.853671 | 49.850468 | Hz | 0.035 | 缺参基准 |
| 变流器 1 虚拟频率 1.47–1.6 s | Fig. 8 | 49.251453 | 49.261544 | Hz | 0.035 | 缺参基准 |
| 变流器 1 虚拟频率 2.28–2.43 s | Fig. 8 | 48.892235 | 48.900781 | Hz | 0.035 | 缺参基准 |
| 首个负荷阶跃的频率下降 | Fig. 8 / Case I | 0.6 | 0.58892382 | Hz | 0.04 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 初始负载功率由原图估计；发布材料未给开关级控制器及准确采样时序。此复跑针对平均模型与 Case I 的阶跃。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
