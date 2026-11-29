# Submodule Capacitance Monitoring Strategy for Phase-Shifted Carrier Pulsewidth-Modulation-Based Modular Multilevel Converters

[Paper](https://doi.org/10.1109/tie.2020.3014572)

Independent numerical study of Capacitor ripple (V). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖MMC 四个子模块的在线电容估计。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| p08 | Fig. 20(a) | [2.15, 2.122, 1.696, 1.3] | [2.1557278, 2.1318734, 1.7061283, 1.2936908] | 0.1 | imposed condition, tracking or synthetic recovery |
| p02_true | Fig. 20(a), Fig. 21(a) | [2.152, 2.131, 1.706, 1.294] | [2.1557278, 2.1318734, 1.7061283, 1.2936908] | 0.12 | imposed condition, tracking or synthetic recovery |
| p10_true | Fig. 20(a), Fig. 21(e) | [2.152, 2.131, 1.706, 1.294] | [2.1557278, 2.1318734, 1.7061283, 1.2936908] | 0.1 | imposed condition, tracking or synthetic recovery |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The original laboratory current and gate recordings are unavailable. Table III capacitances are the measured values from Fig. 20(a). The arm fixture enforces Eq. (5) under the original balanced P points; the resonant circulating-current controller and inverter grid dynamics are outside this fixture.
- Q=0 and ideal supply give a common-phase fundamental current and voltage; the paper's sine/cosine origins are aligned to express that condition. Estimation uses Eq. (9) duty multiplied by measured arm current, not instantaneous switch state.
- 0/30/40 dB estimator sweeps and independently seeded sensor noise are documented. The exact experimental sensor antialias filter, switching dead time and FPGA sequencing are unavailable.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 3 saved arrays (3003 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

该工程复现估计器的电流与电容波形测量通道。三相控制器原始采样记录未公开，另扫噪声与采样相位。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc c sensor. Capacitor ripple (V) against Time (ms).](../figures/model_response.png)

MMC 四个子模块的在线电容估计的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
