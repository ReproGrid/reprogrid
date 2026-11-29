# Modelling of AC/DC Interactions of Converter-Interfaced Resources for Harmonic Power-Flow Studies in Microgrids

[Paper DOI](https://doi.org/10.1109/TSG.2022.3216910)

原 AC/DC 单 CIDER 和公开谐波网，周期解与独立时域积分对照。

第 6 次可见。原文的验证误差保留为参考字段，未把参考误差计为复算。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 给定周期解的显著 DC 谱线均落在偶次 | Sec. V–VI / 交流谐波注入 | True | True |  | – | 缺参基准 |
| 直流侧显著第 6 次谐波出现 | Sec. V–VI / 交流谐波注入 | True | True |  | – | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 数值采用 1/6 周期模型，奇次谱线零结论的范围受周期假设限制。实测功率谱及源控制未披露。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
