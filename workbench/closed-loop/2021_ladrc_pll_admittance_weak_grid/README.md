# Closed-loop workbench study

The physical DC link, three bridge legs, damped LC filters, network and both PLLs reproduce all eight Table II cases on both integration grids. PI-PLL becomes unstable at SCR 1.2; LADRC-PLL still decays. Both 2×2 admittances are measured at 34 frequencies. Following a 5° phase drop at SCR 2, the rail enters a ±2 V band after 29.7 ms with LADRC and 214.2 ms with PI.

The HIL disturbance location, source resistance ratio, DSP timing and protection remain uncertain. At SCR 2 an 8% remote-source sag takes PI outside a ±20% rail envelope. An 8% steady PCC sag instead gives recovery times of 69.4 ms for LADRC and 381.4 ms for PI. Fig. 19/20 source scope measurements and the independent traces are both retained.

真实直流电容、三相桥、阻尼 LC、电网及两套锁相控制在 SCR=3、2、1.5、1.2 复跑。两步长均通过表 II 八项，PI-PLL 在 SCR=1.2 增长，LADRC-PLL 仍衰减。34 个频率点重测 2×2 导纳。SCR=2 相位跌落 5° 后，母线进入 ±2 V 带分别用时 29.7 ms、214.2 ms。

原 HIL 的电压跌落施加位置、源阻比、DSP 与保护未完全给定。SCR=2 时远端电压直接跌 8%，PI 越过母线 ±20% 的分析界限；按 PCC 稳态降 8% 则两者均恢复，LADRC 约 69.4 ms、PI 约 381.4 ms。图 19/20 的原图读值与独立波形均已保留。

50 native projects and a 34-frequency dual-sideband port sweep for each PLL. Set REBUILDIEEE_EMT_STUDIO and run python analyze_release.py; use --ports LADRC 10 1000 and --ports PI 10 1000 to regenerate 272 additional waveforms.

[Paper](https://doi.org/10.1109/tie.2020.3044789) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
