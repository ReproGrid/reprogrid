# Closed-loop workbench study

Six physical switch legs and two isolated winding stars couple to one induction rotor. At 100/200 µs the large-vector fraction from gate-command clocks is 0.73202/0.73196, yielding ideal command-vector magnitude reductions of 7.1804%/7.1822%. Both satisfy the Fig. 4 tolerances of 0.73 ± 0.005 and 7.2 ± 0.05 percentage points. Terminal voltage projections including 4 µs dead time fall by 11.34%/9.59%.

Only the two vector-construction metrics pass. Device commutation conditions, pole count, exact q reference and the C1a estimator implementation are missing. An independent current-model flux estimator is used, with 2/3 pole pairs and 2.5–3.5 A sensitivity. The Fig. 8 VV bench frequencies are 5,140/2,756 Hz versus 3,249/1,618 Hz in this circuit.

六条真实开关桥臂和两个独立星点通过相绕组耦合到共同感应转子。100/200 µs 时实测数字门控大矢量时间占比为 0.73202/0.73196，按该时间积分的理想指令幅值降低 7.1804%/7.1822%；均在图 4 登记的 0.73 ± 0.005 和 7.2 ± 0.05 个百分点内。4 µs 死区下端子实际电压投影分别降低 11.34%/9.59%。

仅两项矢量构造判据通过。母线电流换相条件、转子极对数、精确 q 轴指令和原 C1a 估计器实现缺失，采用独立电流模型磁链估计、2/3 极对及 2.5–3.5 A 灵敏度。图 8 的 VV 台架开关频率为 5140/2756 Hz，本回路得到 3249/1618 Hz。

Table I, Figs. 4 and 8. 200 V, 300 rpm dynamometer, id=0.8 A, iq approximately 3 A, 4 µs dead time, 100/200 µs sample times. Independent 13-virtual-vector and 49-raw-vector controllers use six measured winding currents.

[Paper](https://doi.org/10.1109/tie.2017.2714126) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
