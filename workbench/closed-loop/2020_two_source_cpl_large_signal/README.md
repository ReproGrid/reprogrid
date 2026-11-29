# Closed-loop workbench study

Both native source regulators implement the measured-voltage feedback of Eq. (2). For a 20 s load insertion, 800 and 805 W settled at 30.00 and 29.02 V. At 810 and 825 W the bus crossed the 10 V model boundary. All four published stable/collapsing classifications agreed at 1 ms and 0.5 ms.

The paper represents the converters by regulated current sources. Device switching and hardware validation are open. Exact collapse times depend on the reading criterion. The load current is limited below 10 V, so the plots stop there; collapse times have no registered numerical tolerance.

按图 3 与式 (2) 将两路输出电流接入母线电容和有损电感馈线。20 s 插入恒功率负载后，800、805 W 分别稳定到 30.00、29.02 V；810、825 W 降至模型规定的 10 V 边界。四种稳态分类在 1 ms 与 0.5 ms 步长下均与原文一致。

原文用受控电流源表示变换器，器件开关和硬件尚待验证。恒功率负载在 10 V 以下限流，图中只显示至该边界。原协议仅核对稳定分类，失稳时刻受阈值影响。

Figs. 3 and 7–8, Table IV. Two current-regulated sources drive R–L feeders into a common resistive/constant-power load. The constant power is enabled at 20 s.

[Paper](https://doi.org/10.1109/tsg.2020.2998041) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
