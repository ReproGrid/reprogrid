# Steady torque and load-response time of a PMSM observer

At 500 rpm and 3 Nm, the steady estimate of 2.99003 Nm agrees with 2.98 ± 0.04 Nm. Fig. 10(a) marks the actual load-response duration near 0.07 s. An assumed linear 70 ms load ramp produces a 0.0907 s model settling time against the 0.57 s Table III response time, outside the frozen ±0.08 s.

## Operating conditions and independent checks

We checked Fig. 10(a–d) against Tables II and III on p. 10. For the reduced observer the printed inertia, pole pairs, injection gain, boundary layer and feedback are combined with the protocol’s declared 20 Hz filter and 0.5/s friction. With the state inside its specified boundary layer, an exact linear time response on a 0.1 ms grid is appropriate; the analytical DC solution separately verifies the steady estimate. For each speed and load the illustrative linear ramp uses the source-marked actual load-response duration, not a fitted observer response time. Its shape is assumed. The four source load durations are 0.07/0.13/0.12/0.17 s for 500 rpm half/full and 2000 rpm half/full load. Tables II–III provide the steady and timing comparisons. A finer time grid changes the nominal ideal-step estimate from the previous 0.0406 s to 0.0405 s. The previously required 0.573 s ramp is inconsistent with the plotted first operating point.

## Remaining scope

The paper describes time to the indicated average torque and does not specify a 2% settling criterion. Measured actuator traces, speed-dependent effects and bench filtering remain unavailable. An approximately 0.57 s loading ramp inferred from the response target disagrees with the Fig. 10(a) load annotation.

## 中文结果

500 rpm、3 Nm 工况的稳态估值 2.99003 Nm，符合实测 2.98 ± 0.04 Nm。图 10(a) 实际负载变化的标注时长约 0.07 s；即使按 0.07 s 斜坡加载，独立模型也只需 0.0907 s 进入 2% 带，表 III 为 0.57 s，超出既定 ±0.08 s。

原文报告达到给定平均转矩的响应时间，未明确使用 2% 判据。台架滤波、速度依赖和负载完整时间序列仍缺；此前反求的约 0.57 s 加载斜坡与原图标注不符。

[Source paper](https://doi.org/10.1109/TPEL.2018.2881217)
