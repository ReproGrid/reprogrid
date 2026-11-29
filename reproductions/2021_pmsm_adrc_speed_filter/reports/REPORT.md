# Linear Active Disturbance Rejection Controllers for PMSM Speed Regulation System Considering the Speed Filter

[Paper DOI](https://doi.org/10.1109/TPEL.2021.3098723)

原 ADRC 速度环和三种观察器滤波，按原图向量抽取指定频点。

各 Bode 频点有独立对照，阶跃、带宽和测量噪声分别记录。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| tracking/conventional @632.1 rad/s | Fig. 10 数字化幅频 | 3.1978799 | 3.1163836 | dB | 0.9 | 原文方程或参数 |
| tracking/eso @543.2 rad/s | Fig. 10 数字化幅频 | 0.017667845 | 0 | dB | 0.9 | 原文方程或参数 |
| tracking/pllo @632.1 rad/s | Fig. 10 数字化幅频 | 0.017667845 | 0 | dB | 0.9 | 原文方程或参数 |
| disturbance/conventional @9.9 rad/s | Fig. 10 数字化幅频 | -79.928826 | -80.1727 | dB | 0.9 | 原文方程或参数 |
| disturbance/modified @10.8 rad/s | Fig. 10 数字化幅频 | -78.647687 | -79.415154 | dB | 0.9 | 原文方程或参数 |
| disturbance/eso @9.9 rad/s | Fig. 10 数字化幅频 | -77.580071 | -77.802967 | dB | 0.9 | 原文方程或参数 |
| disturbance/pllo @10.1 rad/s | Fig. 10 数字化幅频 | -95.94306 | -96.377865 | dB | 0.9 | 原文方程或参数 |
| noise/conventional @9869.8 rad/s | Fig. 10 数字化幅频 | -53.238434 | -52.977898 | dB | 0.9 | 原文方程或参数 |
| noise/modified @10087.8 rad/s | Fig. 10 数字化幅频 | -53.238434 | -53.123882 | dB | 0.9 | 原文方程或参数 |
| noise/eso @10087.8 rad/s | Fig. 10 数字化幅频 | -55.587189 | -54.782813 | dB | 0.9 | 原文方程或参数 |
| noise/pllo @10087.8 rad/s | Fig. 10 数字化幅频 | -45.551601 | -45.518858 | dB | 0.9 | 原文方程或参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 台架信号滤波和饱和原始时间序列未公开。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
