# A Phase-Shifted Square Wave Modulation (PS-SWM) for Modular Multilevel Converter (MMC) and DC Transformer for Medium Voltage Applications

[Paper](https://doi.org/10.1109/tpel.2018.2885278)

Independent numerical study of Differential AC voltage (V), AC and DC current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖单级 MMC 的移相方波调制。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| ac_steps_pu | Fig. 5(a) and the paragraph immediately above it | [2, 3, 4] | [2, 3, 4] | 0 | published model, equation, switching state or table-derived check |
| ripple_Hz | Sec. III and Fig. 5(a) | 160000 | 160000 | 1000 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- The four-cell-per-arm prototype uses the stated 250 V and 2 kW rating. The exact RL load branch is unavailable; R=Vdc²/Pnom and the AC reactor uses Table II 25 µH. This is a rated resistive-load assumption with alternate R, M and carrier offset probes.
- Square-wave magnitude 0.8 and offset 0.025 are read approximately from Fig. 2(a) and remain fixed in the native baseline. They are not adjusted against Fig. 5. Carrier alignment is part of the sensitivity.
- The 1:1 arm winding coupling is modeled as ideal with the published magnetizing inductance in each leg. The leakage and semiconductor capacitance are unspecified. Ideal discrete ripple pulse rate is distinct from the dc choke's predicted 2Nfc ripple.
- The verified comparison covers the single MMC stage. The phase and regulation settings of the two-stage prototype are not disclosed.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 1 saved arrays (1057 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

原文未列 RL 负载、精确方波幅值和偏置。用额定功率显式估算负载并做敏感性，图 5(b) 双级故障或闭环调节不在范围。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc psswm. Differential AC voltage (V); AC and DC current (A) against Time (ms).](../figures/model_response.png)

单级 MMC 的移相方波调制的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
