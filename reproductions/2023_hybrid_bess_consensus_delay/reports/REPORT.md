# Distributed Cooperative Control of BESSs in AC and DC Hybrid Microgrid and Its Energy Internet Paradigm

[Paper DOI](https://doi.org/10.1109/TPWRS.2023.3266730)

按六电池簇图与变流器时延环重建功率均分。

条件阈值落在原文两点之间；原波形电压幅值未验收。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 0.5 s 时闭环稳定 | Fig. 11 原大增益时延 | True | True |  | – | 缺参基准 |
| 1 s 时闭环稳定 | Fig. 11 原大增益时延 | False | False |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 各簇完整电压控制延迟没有公开。选定等效耦合增益另外扫描。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
