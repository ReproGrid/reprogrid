# Phase margins of a multisampled LCL current controller

The no-feedforward, PD and P cases give −5.484°, 24.890° and 27.040°. Fig. 16 reports −4.6°, 25.7° and 27.9°. All lie within the frozen ±2°. The LCL frequency of 2516.461 Hz also agrees with 2516 ± 2 Hz.

## Experimental conditions and method

For the three-phase 4 kHz converter, the study uses 4 mH/2 mH inductors, a 3 µF shunt, 20 Ω proportional current gain and 1000 Ω/s resonant gain. Feedforward uses the specified 0.9 proportional coefficient and, for PD, 24 µs derivative coefficient. The moving-ripple filter is evaluated both as a complex frequency response and by a separate discrete filter calculation. We find unity gain above the L2–C resonance for eight samples per switching period with and without PD feedforward, and sixteen samples with P feedforward. Original labels in Fig. 16 include their crossing frequencies, retained alongside our results. Those frequencies have no registered tolerance and are not counted as additional passes.

## Scope and open question

The previous comparison transcribed the PD label as 28.7°. Both the red Fig. 16 annotation and PDF vector text give 25.7°. The declared PR cutoff is 5 Hz, with a 1–10 Hz sensitivity sweep. Hardware sampling jitter and broadband measurements remain open.

## 中文结果

无前馈、PD 前馈、P 前馈的相位裕度分别为 −5.484°、24.890°、27.040°。原图 16 分别标为 −4.6°、25.7°、27.9°，均在既定 ±2° 内。LCL 谐振为 2516.461 Hz，也符合 2516 ± 2 Hz。

旧核对记录把 PD 图注转录成 28.7°。已由原图红色标注及 PDF 文本核实为 25.7°。PR 阻尼带宽沿用已声明的 5 Hz，另给 1–10 Hz 扫描；实机采样抖动和宽带波形仍待验证。

[Source paper](https://doi.org/10.1109/TPEL.2022.3187575)
