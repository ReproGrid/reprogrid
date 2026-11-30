# Closed-loop workbench study

A ten-bus star tests the line coefficient printed after Eq. (4). The resulting 40-state model admits a strict Lyapunov certificate over an independent load-gain box. With the capacitor KCL in Eq. (3), the same operating point has two right-half-plane poles. The predicted growth rate is +10.47/s and the measured rate is about +10.44/s. The original eight- and nine-bus droop networks replay Figs. 4, 5, 7 and 8 at their published times.

The counterexample concerns the displayed line assembly. The vertex LMI on a correct Jacobian and the authors’ actual software are separate questions. Fig. 8 labels the load terminal at bus 7. All eleven levels miss ±0.04 V at the stated 440 V and meet it with a 450 V reference. Bus 7 feeder and load voltages and bus 6 load voltage are reported separately. Original simulation files, hardware switching details and full solver settings remain unavailable.

十母线星形网络给出了式 (4) 后线路系数的反例。按所印系数组装，40 状态系统在独立负载扰动区间内有严格李雅普诺夫证书。用式 (3) 的电容电流平衡后，同一工作点出现一对右半平面极点，增长率约 +10.47/s，工作台测得约 +10.44/s。另搭建原八、九母线的电路和下垂控制器，按原时间重跑图 4、5、7、8。

反例限定于线路系数的组装，不能据此否定用于正确矩阵的 LMI 判据，也无法确定原作者实际使用哪种组装。图 8 图例是母线 7 的负载端电压。给定 440 V 时 11 项均超出原 ±0.04 V；独立改用 450 V 时 11 项均通过。两个母线测点与母线 6 负载端读数分别列出。原仿真文件、硬件开关参数及完整求解器设置仍缺。

Fig. 2 power branches, original 9- and 8-bus systems of Figs. 3 and 6, full-duration Figs. 4, 5, 7 and 8. Separate 10-bus star and 2-bus specialization test explicit line scaling at a positive 19.25 kW operating point.

[Paper](https://doi.org/10.1109/tpwrs.2017.2697765) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the rational Lyapunov certificate and `python3 network_ports.py` for the port polynomial and explicit 40-state check. `python3 analyze_release.py` uses NumPy and SciPy for the Figure 8 operating points and reference-voltage inversions. See [derivation and scope](THEOREM.md).
