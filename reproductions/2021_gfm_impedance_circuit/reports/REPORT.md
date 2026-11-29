# Impedance Circuit Model of Grid-Forming Inverter: Visualizing Control Algorithms as Circuit Elements

[Paper DOI](https://doi.org/10.1109/TPEL.2020.3015158)

按原 GFM 阻抗电路、Table 派生和原时延扫描，核对原图实虚轴。

图轴与实部区域的定义需确认，重算多档延迟下的模式。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 标为 RHP 的绿色示例含负纵坐标 | Fig. 12 复平面与原坐标 | True | True |  | – | 原矢量图坐标核查 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原文章脚注采样配置与频域限幅未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
