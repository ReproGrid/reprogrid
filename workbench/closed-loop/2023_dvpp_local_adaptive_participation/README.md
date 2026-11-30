# Closed-loop workbench study

Three grid-forming converters share bus 2. Starting at 1 MW wind and 2 MW PV, a 28 MW load increase yields about 6.58 MW of support after 25 s on both grids, versus 6.52 MW in Fig. 10. All three baseline shares meet ±0.04. A separate 30-to-2 MW PV dispatch event gives wind/PV shares of 0.716/0.285 with the rating proxy, both outside the frozen band. Weights independently read from Fig. 10 give 0.661/0.340 in a calibrated sensitivity.

Absolute dispatch, actual headrooms, background system loading, line charging, LPV synthesis matrices and some inner gains are missing. Governor, initial-power and DC-energy sensitivities are included. Fast local frequency and high-dispatch DC behavior differ. Scope is Case I and the carrier-averaged option A of Fig. 7a.

三台构网变流器接入九母线。从风电 1 MW、光伏 2 MW 的工作点增加 28 MW 负荷，25 秒后两种步长均得约 6.58 MW 调频功率，原图为 6.52 MW，三个静态份额通过原 ±0.04。另将光伏设定从 30 降到 2 MW，按铭牌估算的风/光份额为 0.716/0.285，两项均超差。采用独立从图 10 读出的权重可得 0.661/0.340，这组依赖原图校准。

原始运行点、实际调频裕度、完整电网调度、线路充电电纳、LPV 控制矩阵及部分内环增益仍待补。对比了两种调速器、多种初始出力及直流储能。调频功率的终值接近原图，快速局部频率和高出力时的直流动态仍有偏差。复现范围是图 7a 的平均开关方案 A 及工况 I。

Case I, bus 2 in the nine-bus grid. Three GFM converters with separate renewable-source current lags (1.5, 0.6, 0.2 s), measured local power, DC energy and cascaded dq loops. Independent 28 MW load and PV dispatch events. Fixed Table V parameters and original Fig. 9 ±0.04 gates.

[Paper](https://doi.org/10.1109/tsg.2023.3311481) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
