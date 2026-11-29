# Robust Control Parameters Design of PBC Controller for LCL-Filtered Grid-Tied Inverter

[Paper DOI](https://doi.org/10.1109/TPEL.2019.2963200)

原文 LCL 和三组整定，求连续环及精确离散环。

连续阶跃的两个调节时间吻合，离散根在不同实施上对稳定性敏感。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| GC3 2% 调节时间 | Fig. 12 / GC3 | 1.03 | 1.044 | ms | 0.06 | 原文参数 |
| GC3 电流超调 | Fig. 12 / GC3 | 20 | 20.785517 | % | 1.5 | 原文参数 |
| GC2 2% 调节时间 | Fig. 12 / GC2 | 4.46 | 4.464 | ms | 0.1 | 原文参数 |
| 额定 LCL 频率 | Sec. IV | 2654 | 2652.5824 | Hz | 8 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 实现级延时与差分频响需要核查。报告列无额外时延和一拍时延的异同。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
