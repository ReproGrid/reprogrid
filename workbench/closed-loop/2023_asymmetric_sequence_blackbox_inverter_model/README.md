# Closed-loop workbench study

A three-wire bridge implements the paper’s decoupled current control and quarter-cycle sequence detector. The two published blackbox transfer functions independently observe the same port. Digitized Fig. 10 measured current steps are −0.653 A (negative d) and −2.011 A (negative q). The identified channels yield −0.657 and −1.986 A. Both physical current components show a sustained response, meeting the two registered qualitative comparisons.

The source omits the filter and controller gains. The independent 0.3 Ω / 3 mH branch changes by −3.662 and −11.423 A. Matching the filter to the published DC admittance gives −0.662 and −1.984 A. That branch is calibrated on the same source. Table I constrains only the product of DC voltage and efficiency. The default 450 V branch draws 4.73 A. The other 18 transfer functions and device firmware are unavailable. Full-device sag validation remains open.

按论文的解耦电流控制和四分之一周波延迟搭建三线并网桥，并在同一端口运行论文公布的两条黑箱传递函数。图 10 实测负序 d、q 电流阶跃为 −0.653、−2.011 A；两条原文传递函数在工作台给出 −0.657、−1.986 A。独立功率级两条电流均出现持续响应，满足两项登记的定性对照。

滤波器和原厂控制器增益未给出。独立 0.3 Ω / 3 mH 支路产生 −3.662 和 −11.423 A 的增量。用原文静态导纳反求滤波器后为 −0.662 和 −1.984 A，属于用已有结果校准。表 I 只确定直流电压与效率的乘积；450 V 默认支路的直流电流为 4.73 A。余下 18 条传递函数和原机固件仍缺，大幅单相跌落未作整机验收。

Table I / Fig. 9 test 3. A 2.1 kW reference and a 191 V positive-sequence terminal voltage. Negative Vd changes from 1.8 V to a Fig. 9 readback of 13.6 V between 0.15 and 0.35 s, holding negative Vq at 1.1 V. Both voltage and current sequence channels are measured.

[Paper](https://doi.org/10.1109/tpel.2023.3296786) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
