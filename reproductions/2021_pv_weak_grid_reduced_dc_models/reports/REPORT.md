# Reactive-power measurement and the PV transfer limit

At the Table I injection of 0.935 pu and a nominal 0.25 pu shunt, an independent steady-state calculation gives 0.744685 pu when zero reactive power uses the converter-side current. Table II reports 0.74 ± 0.007 pu under the frozen comparison protocol.

## Experimental conditions and method

The model uses a 1 pu Thevenin voltage, line R/X = 0.1 and exported P = 0.935 pu. The PCC shunt supplies B times the squared voltage magnitude in the converter-current case. Eliminating the slack angle yields a quadratic in squared PCC voltage. Its discriminant vanishes where the two branches merge. We independently solve phasor balance and its voltage derivative for a double root. Table II labels the quantity Q_PCC. Fig. 1 places the PCC shunt between the converter-side and grid-side currents, making the measurement distinction relevant. These tests do not establish EMT response, dynamic stability limits or measured hardware performance.

## Scope and open question

Using line-side current gives 0.590902 pu outside the same band. The source signal definition is needed to identify the actual measurement channel. This result covers steady-state power flow.

## 中文结果

按表 I 的 P=0.935 pu、并联电纳 0.25 pu，独立求解表 II 稳态潮流边界。以变流器侧电流计零无功时得到 0.744685 pu，落入 0.74 ± 0.007 pu。

以线路侧电流计零无功得到 0.590902 pu，超出同一容差。需测量通道定义才能确认原算例；这里验证的范围是稳态潮流。

[Source paper](https://doi.org/10.1109/TSTE.2021.3061296)
