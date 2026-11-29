# Closed-loop workbench study

Four registered checks pass in the Fig. 4 analytical example. Native terminal-current oscillations yield a coupled critical gain of 20.77636, a local certificate boundary of 18.08535, a fraction of 0.87048 and a boundary frequency of 7.58705 rad/s. The separate six-buck mesh returns all outputs to their own setpoints after the 0.5 V source step. Its node voltages document the independent line realization and carry no original-trace agreement count.

The Fig. 4 source/line resistance split is unspecified and the quoted coupled threshold depends on their sum. The 7.59 rad/s readout is the component-sector loss in Fig. 6, while the coupled network crosses at 7.8265 rad/s. The exact random link lengths and original real-time project are unavailable. No switched/HIL waveform or arbitrary-topology experimental claim is made.

图 4 两节点算例的四个登记点均通过。由原生端口电流振荡得到联网临界增益 20.77636、局部证书边界 18.08535、两者之比 0.87048，以及局部边界频率 7.58705 rad/s。另建的六路 Buck 网状系统在电源增加 0.5 V 后，各路输出回到自身参考。网状系统使用独立抽取的线路长度，其电压波形未计入与原图一致的数量。

图 4 未列源与线路电阻各自的精确值，联网临界增益取决于两者之和。图 6 的 7.59 rad/s 属于局部扇形边界，联网临界振荡频率为 7.8265 rad/s。缺原始随机线路长度和实时仿真工程；开关波形、硬件以及任意拓扑的实验效果均待核实。

Fig. 4 and Eqs. (22)–(30): a stiff voltage supply, series R-L source and line, measured port voltage and the local PI-regulated dynamic load. The unpublished source/line resistances are independently set to 0.5 Ω each. A pulse excites both coupled and isolated load modes. The exponential envelopes and peak periods are fitted from 8 to 40 s. Separate Fig. 10/Table I mesh: two 30 V ideal sources, ten R-L links, six averaged buck stages with input capacitors, six 3 Ω loads and lead-lag compensators of Eq. (9). Gain scale α=10; bus 5 increases by 0.5 V. The Appendix A random line realization is independent.

[Paper](https://doi.org/10.1109/TPWRS.2021.3110803) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
