# Closed-loop workbench study

Thirteen positive-sequence injections into the wind converter place the lower impedance crossing at 84.26 Hz against the published 85 ± 2 Hz. At 1.25 MW without the BESS the incremental terminal-power oscillation grows (+0.72 per second). Both observations pass on both grids. At Dd=40, the third original check depends on the unpublished sensor cutoff: +6.89 per second at 100 Hz and -3.47 at 200 Hz.

Under the prespecified 100 Hz assumption, two of the three original gates pass. The other cutoffs are sensitivity cases. Both controllers are exercised through the grid-voltage dip, recovery and 1% frequency disturbance. The original sensing bandwidth, timing and hardware signals remain unavailable. No claim is made for the complete turbine, real battery dynamics or every network mode.

在风机变流器端口逐频注入正序电压，13 个频点测得低频侧幅值交点为 84.26 Hz，原文为 85 ± 2 Hz。未接储能时，1.25 MW 下的小扰动功率振荡增长率为 +0.72 s⁻¹。两项均在两个步长下通过。第三项 Dd=40 的阻尼方向取决于未公开的测量带宽，100 Hz 时为 +6.89 s⁻¹，200 Hz 时为 -3.47 s⁻¹。

按先登记的 100 Hz 假设，三项原判据通过两项。其余带宽仅作敏感性。两种控制器均经历了电网降压、恢复及 1% 降频。原文未提供传感器带宽、时序和实物波形；风轮直流侧、电池内部动态及所有可能的耦合模态仍待核验。

Tables I and II; Figs. 2, 4, 5, 8, 9, 11. Two 1400 V averaged converter bridges, three-phase electrical branches, 1.25 MW wind converter, 560 V PCC phase peak, 50 Hz, L1=L2=0.1 mH, Lgrid=0.4 mH and Rgrid=0.01 Ω. Measured phase currents, PLL, current PI, swing and reactive-power loops. The source treats the DC supplies as stiff.

[Paper](https://doi.org/10.1109/tpel.2024.3354409) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
