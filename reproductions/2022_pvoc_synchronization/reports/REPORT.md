# Enhanced Synchronization Stability of Grid-Forming Inverters With Passivity-Based Virtual Oscillator Control

[Paper DOI](https://doi.org/10.1109/TPEL.2022.3187402)

原网构 VOC 拓扑，按两类故障和快慢增益执行原算法。

12 种同步分类在 SI 口径可对照，标幺版本需分别看。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| ocf_fast dVOC1 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| ocf_fast dVOC2 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| ocf_fast PVOC 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| ocf_slow dVOC1 同步恢复 | Figs. 6–9 | False | False |  | – | 原文方程或参数 |
| ocf_slow dVOC2 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| ocf_slow PVOC 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| scf_fast dVOC1 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| scf_fast dVOC2 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| scf_fast PVOC 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| scf_slow dVOC1 同步恢复 | Figs. 6–9 | False | False |  | – | 原文方程或参数 |
| scf_slow dVOC2 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |
| scf_slow PVOC 同步恢复 | Figs. 6–9 | True | True |  | – | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 硬件限流口径未取得，标幺归算按单独敏感性。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
