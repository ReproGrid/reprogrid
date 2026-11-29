# A Resolution-Enhanced Sliding Matrix Pencil Method for Evaluation of Harmonics Distortion in Shipboard Microgrids

[Paper DOI](https://doi.org/10.1109/TTE.2020.3020820)

重建原文舰载电网信号及半周滑窗算法，从数据矩阵特征根重识别。

干净条件的谱线与源工况一致，半周截窗的噪声下误差需单独看。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 干净原工况的频率分量数（含基波） | Sec. III / 原文合成谐波 | 9 | 9 | 个 | 0 | 原文合成信号 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 录波器的原始信号不可得，只有公布的合成工况和人为噪声扫描。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
