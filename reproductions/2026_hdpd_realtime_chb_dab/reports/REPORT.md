# Hybrid Data-Physics-Driven Modeling Method for Real-Time Simulation of Cascaded Power Electronics Systems

[Paper DOI](https://doi.org/10.1109/TPEL.2025.3597458)

原三模块 CHB-DAB 与作者存档矩阵，按 32 开关状态在 250 ns 离线重跑。

公开包依据文献声明的 32 个开关转移标识和原系统物理参数，独立生成每个转移的 6×6 矩阵。开关组合数属于既定输入，矩阵维数属于结构核对。连续时序比较面向独立模拟和模块耦合。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 开关组合数 | 原作者 MAT / 250 ns | 32 | 32 | 个 | 0 | 原始作者数据与独立正向模型 |
| 状态转移矩阵形状 | 原作者 MAT / 250 ns | 6×6 | 6×6 |  | – | 原始作者数据与独立正向模型 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- FPGA 实际计时、原 PI 工程和 AC 输入幅值的实物数据未齐。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
