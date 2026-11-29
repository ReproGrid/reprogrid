# On Equivalent Dynamic Damping of Power Synchronization Control for Grid-Forming Converters Considering Transient Stability

[Paper DOI](https://doi.org/10.1109/TIE.2026.3734418)

原 PSC、动态阻尼、两组电压与相角工况，按线/限流拓扑逐个二分求临界清除期。

12 项按原表恢复时间逐条验收，非平滑点的状态连续口径保留。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| LPF 限流=False 工况1 | 原临界清除时间全表 | 786 | 786.04126 | ms | 2 | 原文方程或参数 |
| LPF 限流=False 工况2 | 原临界清除时间全表 | 638 | 637.90894 | ms | 2 | 原文方程或参数 |
| PI 限流=False 工况1 | 原临界清除时间全表 | 606 | 606.47583 | ms | 2 | 原文方程或参数 |
| PI 限流=False 工况2 | 原临界清除时间全表 | 431 | 431.18286 | ms | 2 | 原文方程或参数 |
| LL 限流=False 工况1 | 原临界清除时间全表 | 908 | 908.53882 | ms | 2 | 原文方程或参数 |
| LL 限流=False 工况2 | 原临界清除时间全表 | 609 | 610.0769 | ms | 2 | 原文方程或参数 |
| LPF 限流=True 工况1 | 原临界清除时间全表 | 305 | 305.63354 | ms | 2 | 原文方程或参数 |
| LPF 限流=True 工况2 | 原临界清除时间全表 | 198 | 197.72339 | ms | 2 | 原文方程或参数 |
| PI 限流=True 工况1 | 原临界清除时间全表 | 215 | 215.54565 | ms | 2 | 原文方程或参数 |
| PI 限流=True 工况2 | 原临界清除时间全表 | 125 | 125.21362 | ms | 2 | 原文方程或参数 |
| LL 限流=True 工况1 | 原临界清除时间全表 | 322 | 322.35718 | ms | 2 | 原文方程或参数 |
| LL 限流=True 工况2 | 原临界清除时间全表 | 186 | 186.55396 | ms | 2 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 保持原交流降阶模型。硬件逆变器不同的换流延迟和饱和入口未估计。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
