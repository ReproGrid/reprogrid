# Distributed Control for a Modular Multilevel Converter

[Paper DOI](https://doi.org/10.1109/TPEL.2017.2751254)

原单相 MMC、六子模块及电流／电压两种分布式运行模式逐开关复算。

此范围的 7 项中有 0 项超出表列容差。

## 原文对照 / Paper comparisons

| 指标 / Metric | 原文位置 / Source | 原文值 / Paper | 计算值 / Model | 单位 / Unit | 容差 / Tolerance | 工况 / Conditions |
|---|---|---:|---:|---|---:|---|
| 稳态输出电平数 | 同相分布式载波 / 三子模块每桥臂 | 7 | 7 | 级 | 0 | 原文方程或参数 |
| 子模块 1 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.50445 | V | 1 | 缺参基准 |
| 子模块 2 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.698825 | V | 1 | 缺参基准 |
| 子模块 3 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.676468 | V | 1 | 缺参基准 |
| 子模块 4 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.565116 | V | 1 | 缺参基准 |
| 子模块 5 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.725062 | V | 1 | 缺参基准 |
| 子模块 6 的电压均值 | 原每子模块 80 V 均压目标 | 80 | 80.668893 | V | 1 | 缺参基准 |

The evidence applies to the listed operating points and assumptions. Paper comparisons were repeated against the indexed source material and the public model outputs. Reference values and measurement locations are recorded in the JSON results. The package replays the model and checks its archived outputs.

## 参数与范围 / Parameters and scope

- 分布式报文抖动、子模块 ESR 和实际低速载波的采样相位不齐。80 V 行衡量参考跟踪。

See the [model protocol](../configs/protocol.json) for operating conditions, inferred parameters and numerical settings. Hardware testing is outside this release.
