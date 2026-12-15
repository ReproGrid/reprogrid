# Prescribed PWM and power-stage measurements

The editable Table I set 2 circuit includes the full bridge, LLC tank, 33:1 transformer and four rectifier diodes. At the original 25 ns step and the 312.5 and 500 kHz rated-load points, the mapped and separately solved backward-Euler traces agree within 0.000001% current NRMSE and 2 nV mean output error. Four registered software comparisons pass.

Halving the integration step changes the mean output at 312.5 kHz from 18.446 to 18.730 V. The 0.26 s frequency-step peak also depends on PWM counter continuity. The original shorting impedance, counter policy, Table IV captures, fixed-point implementation and FPGA deadline remain open.

采用表 I 第 2 组参数，在工作台中重建全桥、LLC 谐振槽、33∶1 变压器与四二极管整流。用 25 ns 原步长跑 312.5 kHz 和 500 kHz 额定负载。直接映射与独立后向欧拉的谐振电流 NRMSE 均低于 0.000001%，输出平均值差小于 2 nV，通过 4 项原登记软件对照。

积分步长减半后，312.5 kHz 的输出均值从 18.446 V 变为 18.730 V，表明同一步长的一致性和步长误差须分别验收。0.26 s 频阶处的电流峰值随 PWM 计数器连续或重置而变。原短接阻抗、计数器策略、Table IV 录波、定点实现和 FPGA 实时期限仍待核验。

The native projects retain all four primary switches, the resonant inductor and capacitor, the magnetizing branch, the 33:1 transformer, all four secondary diodes, and the 3 mF capacitor with its 0.144 Ω load. The input is 400 V. Bridge resistances of 1 mΩ and 100 kΩ and zero initial stored energy for the 49.99 ms warm-up follow the existing reproduction protocol. The two 20 µs projects load their own warm-up states from `protocol.json`. The fine circuit uses a 12.5 ns integration step and the same 25 ns command clock. In PHIL, select ordinary backward Euler at 25 ns on the same circuit to run the independent numerical reference. The original software-equivalence tolerances are 2% for current NRMSE and 0.5 V for mean output-voltage difference.

[Paper](https://doi.org/10.1109/TIE.2020.2998746) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
