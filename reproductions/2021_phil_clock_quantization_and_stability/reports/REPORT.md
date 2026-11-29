# Dual-clock delay quantization in a PHIL interface

The minimum, maximum and delay-step span agree exactly at 10, 30 and 80 µs in Table I, Case A. Independent Nyquist counts confirm Fig. 5 stability at 450 and 550 µs and instability at 650 µs.

## Experimental conditions and method

We read Table I on manuscript p. 8 and the fixed-delay comparison in Fig. 5 on p. 6. The simulator and the 200/3 µs interface clock run on an integer grid of thirds of a microsecond. Call and return events advance to their receiving clock ticks. For steps shorter than the interface period, total transport includes 2 µs plus the difference of the two clock periods, following the Table I communication column. For longer steps transport totals 4 µs. Each reported delay is measured at the simulator clock. Five selected rows and 200 relative clock phases are evaluated. The separate fixed-delay model uses the published impedance ratio 1/1.005, damping 0.63 and natural frequency 6523.28 rad/s. Pole stability is inferred from the open-loop contour winding and cross-checked using gain-crossing phase margins. A clock phase sweep is not an empirical probability distribution.

## Scope and open question

A 20 µs simulator step gives 140–220 µs versus 140–240 µs in the table. A 50 µs step gives 150–250 µs versus 160–240 µs. The frozen exact-match criterion is retained. Original hardware timestamps are unavailable.

## 中文结果

在表 I 工况 A 的 10、30、80 µs 三个步长，最小延迟、最大延迟与变化步数逐项吻合。独立 Nyquist 计算支持图 5 在 450、550 µs 稳定、650 µs 失稳的结论。

20 µs 步长给出 140–220 µs，表中为 140–240 µs；50 µs 步长给出 150–250 µs，表中为 160–240 µs。沿用整步精确匹配，原采样与硬件时间戳未公开。

[Source paper](https://doi.org/10.1109/TIE.2020.2972454)
