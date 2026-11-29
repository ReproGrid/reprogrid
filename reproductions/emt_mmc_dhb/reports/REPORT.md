# Double Half-Bridge Submodule-Based Modular Multilevel Converters With Reduced Voltage Sensors

[Paper](https://doi.org/10.1109/tpel.2020.3026394)

Independent numerical study of Voltage (V), Insertion. Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖双半桥 MMC 单传感器电容估计。报告逐项列明原文位置、计算值和原先冻结的容差。

## Registered comparisons

| Quantity | Paper location | Published or derived reference | Independent result | Absolute tolerance | Comparison scope |
|---|---|---:|---:|---:|---|
| TableV_voltage_Eq1 | Eq. (1), Table V | 50 | 50 | 1e-10 | published model, equation, switching state or table-derived check |
| TableII_sensor | Table II and Fig. 2 | [0.36057692, 51.081731, 51.442308, 0, 4.3605769, 53.081731, 53.442308, 4, -0.36057692, 48.918269, 48.557692, 0, 3.6394231, 50.918269, 50.557692, 4] | [0.36057692, 51.081731, 51.442308, 0, 4.3605769, 53.081731, 53.442308, 4, -0.36057692, 48.918269, 48.557692, 0, 3.6394231, 50.918269, 50.557692, 4] | 1e-10 | published model, equation, switching state or table-derived check |
| TableI_states | Table I, Fig. 1(b) | [1153.8462, 0, 1153.8462, 1153.8462, 0, 1153.8462, 0, 0, 1153.8462, 0, 1153.8462, 1153.8462, 0, 1153.8462, 0, 0, -1153.8462, -0, -1153.8462, -1153.8462, -0, -1153.8462, -0, -0, -1153.8462, -0, -1153.8462, -1153.8462, -0, -1153.8462, -0, -0] | [1153.8462, 0, 1153.8462, 1153.8462, 0, 1153.8462, 0, 0, 1153.8462, 0, 1153.8462, 1153.8462, 0, 1153.8462, 0, 0, -1153.8462, 0, -1153.8462, -1153.8462, 0, -1153.8462, 0, 0, -1153.8462, 0, -1153.8462, -1153.8462, 0, -1153.8462, 0, 0] | 1e-08 | published model, equation, switching state or table-derived check |
| TableIII_gate_state | Table III and Eqs. (4)–(5) | [0, 1] | [0, 1] | 0 | published model, equation, switching state or table-derived check |

The source column includes published numbers and references evaluated from paper equations. The protocol records how each target is obtained. Counts apply only to these rows.

## Model conditions

- Table V fixes the 300 V, 3 DHB per arm, 3.9 mF, 1.8 mH and 400 Hz laboratory hardware. The dedicated voltage-sensor fixture forces 4.5 A, half the high phase-current label in Fig. 11, and reverses it to exercise Table I. A 2 V initial spread is a sensitivity case.
- The phase-leg model uses the published shifted carrier times and a feedforward command derived from Rload and Lf+Larm/2. The proprietary DSP/FPGA current and balancing gains, arm series resistance and ADC delay are absent. The 80 ms command transition is a local test time.
- Measured sensor samples at exact carrier extrema are used for Eqs. (6)–(8). Numerical sampling skew is reported from the model; original Fig. 11–12 hardware waveforms remain contextual.

## Reproduction scope

Fresh runs of the independent numerical implementation in two isolated Python environments reproduced 4 saved arrays (4000 rows) element for element. Computed metrics and diagnostics matched the archived numerical outputs.

采用公开载波和基于负载参数的电压前馈。9 A 与 4.5 A 命令下的工频电流为 8.737 A 与 4.269 A。原 DSP/FPGA 的实测环路参数待补。

Hardware measurements and reproduction of the complete original experiment are outside the verified scope.

## Figure

![Numerical model output for mmc dhb. Voltage (V); Insertion against Time (ms).](../figures/model_response.png)

双半桥 MMC 单传感器电容估计的独立模型结果。图中各工况使用同一份冻结参数，坐标轴标明物理量及单位。
