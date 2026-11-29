# Closed-loop workbench study

Two complete Table II real modes matched on both grids: S7 = −30.0000 and S8 = −645.4222 per second, compared with −30 and −645, each ±0.5. All sixteen real and imaginary components are retained in the receipt. The printed slow-mode pair was not recovered. The four-source Fig. 8 power network operates at its calculated pre-event 400 V PCC with 42 kW of load; this project verifies initialization only.

Using the stated physical CPL and Eq. (9), the slowest measured real part is −0.07370 per second; using both printed signs of Eqs. (15)/(17) produces a positive pole. The 50 s four-DER simulation does not match the Fig. 10 bound of 7 V. The DC link voltage, inner modulation/decoupling/feedforward, sampling, individual load-controller bandwidths and real-time files are unavailable. The mismatch does not establish that the control method fails.

表 II 的两个完整实根在两个步长下均通过：S7 为 −30.0000、S8 为 −645.4222 每秒，原值为 −30、−645，原容差均为 ±0.5。回执保留八个模态的全部十六个分量。原表的慢模态对未重得。四机功率电路在论文初始三处共 42 kW 负荷下建立了 400 V PCC 工作点，四机只计入初始化核验。

按恒功率定义和式 (9)，测得最慢实部为 −0.07370 每秒；同时采用式 (15)/(17) 的印刷符号会出现正实根。完整 50 s 四机仿真未满足图 10 的 7 V 电压偏差。缺直流输入、内环调制与解耦前馈、采样、四机试验各负载带宽和实时工程。现有差异尚不能判定控制方法失效。

Table II and Fig. 1/5 use a 400 V PCC, 10 kW CPL and two controlled voltage ports with 0.15/0.45 Ω feeders, as stipulated in Sec. IV. Native perturbations identify all eight modes from the recovered state-transition dynamics. The Fig. 8 pre-event project separately implements four averaged converters, 6 mH / 12.5 µF filters, Table III two-loop PI, nine R-L feeders, five 14 kW CPL ports, the two-layer controller and 200 ms first-order communication. Converter input voltage is independently assumed to be 600 V; the paper does not specify the source or modulator normalization.

[Paper](https://doi.org/10.1109/TSG.2021.3060074) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
