# Can one rate-measurement window explain both controllers?

The source is the accepted manuscript of *Characteristics of Parallel Inverters Applying Virtual Synchronous Generator Control*. PDF p. 9 contains Table I and Fig. 15. Panel (a) shows frequency; panel (b) gives the timing of the active-power step. The text reports 1.1 Hz/s for droop, and prints 0.16 **Hz** for the VSG in the sentence about its rate of change. The registered comparison treats the latter number as a rate in Hz/s, with absolute tolerance 0.03 Hz/s. The original measurement algorithm and window remain unspecified.

## Registered result

For two identical 5 kW units at 50 Hz, inertia constant 3 s, droop 0.01 and a 2.5 kW total step, symmetry gives each unit a 0.25 pu change. The common mode has time constant 0.060 s and final frequency fall 0.125 Hz. Its analytical initial rate is 2.08333 Hz/s. This misses the registered 0.16 ± 0.03 Hz/s comparison.

## Independent test against both plotted controllers

Fig. 15(a) is calibrated at 0.2 rad/s per vertical division and 0.2 s per horizontal division. The power step in (b) identifies the first interior gridline for event registration. The public extractor measures the frequency difference from the median pre-event baseline. It averages the endpoint in a 2 ms centered interval and divides by the elapsed window. The range of window widths is 20–990 ms in 1 ms increments. Figure-derived quantities are reported to a precision appropriate to the graph.

Across windows compatible with the VSG number (660–964 ms), the droop trace also gives about 0.130–0.189 Hz/s. The common estimator therefore cannot explain the quoted droop rate of 1.1 Hz/s at the same time. Shifting the endpoint registration by ±0.5 ms leaves that conclusion intact. For example, at 100 ms the figure gives about 1.02 Hz/s for the VSG and 1.25 Hz/s for droop; at 800 ms both give about 0.157 Hz/s. The source text provides no tolerance for the extra droop check. It is kept separate from the registered result.

The figure readings test this one estimator. Different filters, a local derivative, or separate windows remain possible. The independently computed common-mode trajectory covers the frequency transient of the symmetric two-unit case. The original waveform-processing chain and the implementation of the bench controllers remain unknown.

## 中文说明

图 15(a) 才是频率曲线，(b) 是有功阶跃。表 I 的对称两机模型给出初始变化率 2.08333 Hz/s，仍超出原登记的 0.16 ± 0.03 Hz/s；原稿该句实际印作 0.16 Hz。用阶跃前频率到窗口终点的割线斜率计算，660–964 ms 的窗口可解释 VSG 的数字，但相同窗口给出的下垂控制结果仅为 0.130–0.189 Hz/s，距正文的 1.1 Hz/s 很远。±0.5 ms 的事件对齐敏感性没有改变这一判断。原始测量窗、微分算法和滤波配置仍待核对。
