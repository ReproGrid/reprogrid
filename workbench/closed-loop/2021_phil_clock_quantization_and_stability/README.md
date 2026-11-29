# Closed-loop workbench study

A resistive simulated grid, current feedback, delayed amplifier and resistive HUT form one power loop. The measured free-current modes decay at 450 and 550 µs and grow at 650 µs on both integration grids, matching the three Fig. 5 classifications. At 550 µs the growth rates are −0.138 and −0.164 per second. Fig. 6 is separately replayed with both delay changes.

The three registered comparisons are stability classifications. Fig. 6 uses an independently normalized 1 pu sine source. Late current RMS from 2.50 to 2.65 s is grid-sensitive, reaching 4.01/2.64 pu at 4/2 µs. Actual amplifier limits, noise and timing logs remain unavailable. The digital clock tests and different experimental impedances in Tables I and II require separate comparisons.

模拟侧电阻、实测电流反馈、延迟功放和被测电阻连成同一功率回路。使用两种积分步长时，450、550 µs 的自由电流衰减，650 µs 的自由电流增长，三项均与图 5 一致。550 µs 接近稳定边界，两步长实测增长率分别为 −0.138、−0.164 s⁻¹。另按图 6 的时刻复跑两次延迟切换。

三项门槛是原文稳定性分类。图 6 幅值用 1 pu 正弦源独立重建，后段 2.50–2.65 s 的电流 RMS 对步长敏感，4/2 µs 分别为 4.01/2.64 pu。图 6 的同相噪声、实物功放限幅和工业控制器时序尚无实测记录；表 I、II 的数字时钟和实验台电阻条件另行核查。

Figs. 4–6 and Eqs. (22)–(26): Rsim=1, RHUT=1.005, amplifier natural frequency 6523.28 rad/s, damping 0.63. The Fig. 6 delay alternates 450/550 µs every 300 µs until 2 s, is then held at 550 µs, and steps to 650 µs at 2.1 s.

[Paper](https://doi.org/10.1109/tie.2020.2972454) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
