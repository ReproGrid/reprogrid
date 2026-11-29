# Distributed Secondary Control for Current Sharing and Voltage Restoration in DC Microgrid

[Paper DOI](https://doi.org/10.1109/TSG.2019.2956515)

原文四台节点、环形二次通信、阻性与恒功率负荷采用相同接入时序。

48 V 恢复的稳态值一致。动态接入对母线储能及 CPL 带宽敏感。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 阻性负荷 平台 1 电压 | Fig. 4(b) | 42 | 42.331736 | V | 0.5 | 原文参数 |
| 阻性负荷 平台 2 电压 | Fig. 4(b) | 48 | 48 | V | 0.5 | 原文参数 |
| 阻性负荷 平台 3 电压 | Fig. 4(b) | 48 | 48 | V | 0.5 | 原文参数 |
| 阻性负荷 平台 4 电压 | Fig. 4(b) | 48 | 48 | V | 0.5 | 原文参数 |
| CPL 平台 1 电压 | Fig. 5(b) | 39.7 | 39.532139 | V | 0.5 | 原文参数 |
| CPL 平台 2 电压 | Fig. 5(b) | 48 | 48 | V | 0.5 | 原文参数 |
| CPL 平台 3 电压 | Fig. 5(b) | 48 | 48 | V | 0.5 | 原文参数 |
| CPL 平台 4 电压 | Fig. 5(b) | 48 | 48 | V | 0.5 | 原文参数 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 原电路母线等效寄生储能和初始状态欠缺。平台比较、短时阶跃与闭环特征值各自保留。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
