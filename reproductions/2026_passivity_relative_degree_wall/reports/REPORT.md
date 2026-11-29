# Relative-Degree Wall Restricts Passivity-Based Stability Analysis in Inverter-Dominant Grids

[Paper DOI](https://doi.org/10.1109/TPWRS.2026.3731445)

用原文相对阶数级联、归一化一阶环节和单回路网强，复算封闭特征根。

此范围的 6 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| SCR=3 闭环稳定 | Fig. 2 / 相对阶数与强弱网 | True | True |  | – | 原文结构及归一化参数 |
| SCR=10 闭环稳定 | Fig. 2 / 相对阶数与强弱网 | False | False |  | – | 原文结构及归一化参数 |
| 相对阶数 1 全频非负实部 | Fig. 2 / 相对阶数与强弱网 | True | True |  | – | 原文结构及归一化参数 |
| 相对阶数 2 全频非负实部 | Fig. 2 / 相对阶数与强弱网 | False | False |  | – | 原文结构及归一化参数 |
| 相对阶数 3 全频非负实部 | Fig. 2 / 相对阶数与强弱网 | False | False |  | – | 原文结构及归一化参数 |
| 相对阶数 4 全频非负实部 | Fig. 2 / 相对阶数与强弱网 | False | False |  | – | 原文结构及归一化参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- Fig. 2 单元级响应的未公布幅值和实际硬件延迟留在假设。这里检验机制和稳定性方向。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
