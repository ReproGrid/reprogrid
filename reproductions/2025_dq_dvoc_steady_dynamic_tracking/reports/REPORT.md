# A Dispatchable Virtual Oscillator Controller in the dq Frame With Enhanced Grid-Forming Power Reference Tracking Capability

[Paper DOI](https://doi.org/10.1109/TPEL.2025.3556325)

原 dVOC 与 dq 定态、控制相位延迟。

此范围的 4 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| Qref=0 pu 的无功误差幅值 | 原 dVOC 经典通道的无功误差 | 0 | 0 | pu | 0.035 | 缺参基准 |
| Qref=0.1 pu 的无功误差幅值 | 原 dVOC 经典通道的无功误差 | 0.088 | 0.085265803 | pu | 0.035 | 缺参基准 |
| Qref=0.2 pu 的无功误差幅值 | 原 dVOC 经典通道的无功误差 | 0.191 | 0.18576964 | pu | 0.035 | 缺参基准 |
| Qref=0.3 pu 的无功误差幅值 | 原 dVOC 经典通道的无功误差 | 0.457 | 0.44597361 | pu | 0.035 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原 PWM 测量窗口和实物虚拟电阻损耗不全。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
