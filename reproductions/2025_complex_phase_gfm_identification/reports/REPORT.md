# Complex-Phase, Data-Driven Identification of Grid-Forming Inverter Dynamics

[Paper DOI](https://doi.org/10.1109/TSG.2025.3591891)

原作者 Zenodo 的 dVOC 与 PHIL 记录，按冻结同源参数做开环误差与因果初始化测试。

此范围的 5 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| emt_test 数据的时间轴步长 | 原作者公开轨迹、论文给出的 1 ms | 0.001 | 0.001 | s | 1e-08 | 原公开数据 |
| emt_ood 数据的时间轴步长 | 原作者公开轨迹、论文给出的 1 ms | 0.001 | 0.001 | s | 1e-08 | 原公开数据 |
| phil_voltage 数据的时间轴步长 | 原作者公开轨迹、论文给出的 1 ms | 0.001 | 0.001 | s | 1e-08 | 原公开数据 |
| phil_combined 数据的时间轴步长 | 原作者公开轨迹、论文给出的 1 ms | 0.001 | 0.001 | s | 1e-08 | 原公开数据 |
| phil_ood 数据的时间轴步长 | 原作者公开轨迹、论文给出的 1 ms | 0.001 | 0.001 | s | 1e-08 | 原公开数据 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原识别训练停止细节、软件随机性及完整设备数据未公开。所有复算 R² 与 RMSE 入敏感性。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.

The five source comparisons cover the 1 ms sampling interval of the public EMT and PHIL records. Prediction R² and RMSE describe the fit of this implementation. [Data attribution](../data/ATTRIBUTION.md).
