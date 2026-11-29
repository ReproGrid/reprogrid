# Medium-Voltage Converter Solution With Modular Multilevel Structure and Decentralized Energy Storage Integration for High-Power Wind Turbines

[Paper DOI](https://doi.org/10.1109/TPEL.2021.3077501)

原双串 H 桥、5 mH 与 12 Ω 负荷及 10 kHz 载波，重算模块轮换。

此范围的 4 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 端口 1 负载电压基波幅值 | Fig. 16 / 同频端口 | 60 | 59.993192 | V 峰值 | 1 | 缺参基准 |
| 端口 2 负载电压基波幅值 | Fig. 16 / 同频端口 | 60 | 59.993192 | V 峰值 | 1 | 缺参基准 |
| 不同频端口 1 输出基频 | Fig. 17 / 双频 | 50 | 50 | Hz | 0.4 | 缺参基准 |
| 不同频端口 2 输出基频 | Fig. 17 / 双频 | 10 | 10 | Hz | 0.4 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 物理样机的缓冲支路与换流死区不完全公开；DC 电流和测量视窗欠缺。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
