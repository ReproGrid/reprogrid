# Global Optimality of Inverter Dynamic Voltage Support

[Paper DOI](https://doi.org/10.1109/TPWRS.2021.3133715)

保留原网侧 Thevenin、原峰值电流与分段动态算法。

此范围的 3 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| A 母线正序电压理论值 | 三相不平衡动态电压支撑 | 0.55 | 0.55 | pu | 0.002 | 原文方程或参数 |
| B 母线正序电压理论值 | 三相不平衡动态电压支撑 | 0.5157 | 0.51569998 | pu | 0.002 | 原文方程或参数 |
| C 母线正序电压理论值 | 三相不平衡动态电压支撑 | 0.1557 | 0.15576475 | pu | 0.002 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原台架正负序估计、源轨迹和限幅细节不齐。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
