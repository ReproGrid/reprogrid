# Closed-loop workbench study

A feedback amplifier and resistive load reproduce all three Fig. 5 stability classifications. Fig. 6 switches delay at 2 and 2.1 s. Two clock domains are also exercised at 200 initial phases per case. The measured returns match 54 of 57 tabulated theoretical timing fields exactly on both integration grids, yielding 57/60 registered comparisons overall.

Table I gives a 240 µs maximum at a 20 µs DRTS step versus 220 µs measured here. At 50 µs it gives 160–240 µs versus 150–250 µs. All three separate hardware fields match for four of eight Table II rows. Late Fig. 6 amplitudes depend on numerical resolution and saturation; 2.50–2.65 s RMS is 4.01/2.64 pu at 4/2 µs. Original timestamp records and amplifier limits are unavailable.

在工作台搭建带反馈的功放和电阻负载，图 5 的三种稳定性分类均通过。图 6 在 2 s、2.1 s 两次改变延迟。另将 DRTS 和功率接口的时钟接入回路，逐工况改变 200 次相位，在两种积分步长下，表 I、II 的 57 项理论延迟和变化步数中有 54 项精确相等，合计通过 57/60 项。

表 I 在 DRTS 步长 20 µs 时，最大延迟实得 220 µs、原表 240 µs。50 µs 时实得 150–250 µs、原表 160–240 µs。表 II 另列硬件实验值，八种步长中四种三项均吻合。晚段图 6 电流幅度对积分步长和功放限幅敏感，2.50–2.65 s 的 RMS 在 4/2 µs 下为 4.01/2.64 pu。原始时钟和功放记录未公开。

Figs. 4–6 and Eqs. (22)–(26): Rsim=1, RHUT=1.005, amplifier natural frequency 6523.28 rad/s, damping 0.63. The Fig. 6 delay alternates 450/550 µs every 300 µs until 2 s, is then held at 550 µs, and steps to 650 µs at 2.1 s. Case A is a digital echo. Case B uses Rsim=0.066 Ω and RHUT=15.87 Ω, separately from the Fig. 5/6 power-system values.

[Paper](https://doi.org/10.1109/tie.2020.2972454) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
