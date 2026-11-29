# Admittance Modeling and Stability Analysis of Grid-Connected Inverter With LADRC-PLL

[Paper DOI](https://doi.org/10.1109/TIE.2020.3044789)

原网侧跟网 VSC 和 LADRC／PI 观测结构。

此范围的 8 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| LADRC SCR=3 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| LADRC SCR=2 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| LADRC SCR=1.5 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| LADRC SCR=1.2 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| PI SCR=3 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| PI SCR=2 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| PI SCR=1.5 稳定 | Table II / 弱网案例 | True | True |  | – | 缺参基准 |
| PI SCR=1.2 稳定 | Table II / 弱网案例 | False | False |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原滤波串联损耗和噪声未公开。比较按无损线路的同工况。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
