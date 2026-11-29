# Closed-loop workbench study

Mode 1 of Fig. 1 must give identical current derivatives in identical output branches at a symmetric initial state. Row 5, column 2 of Eq. (12) in the public author manuscript is zero. At 100 V and zero parasitics the two printed slopes are 83,333 and 166,667 A/s. An independent nodal calculation gives equal slopes in all 18 finite-resistance and load cases. Native circuits verify symmetry, all eight switching states and measured-state closed-loop prediction.

The theoretical reference-voltage relation gives utilization 1. The independent closed-loop simulations do not place all three line fundamentals within 1 ± 0.002. Both the Table II weight 9.9 and the text’s 0.10 are tested. Bench losses, initial conditions, neutral connection, measurement timing and firmware are incomplete. The matrix counterexample does not establish a prototype failure.

图 1 的两条相同输出支路在 Mode 1 和对称初值下必须有相同的电流导数。作者公开稿式 (12) 第 5 行第 2 列取零，使 100 V、零寄生时预测的两支路斜率分别为 83,333 和 166,667 A/s。独立节点法在 18 组正寄生及负载条件下均得到两支路相等。原生三开关电路验证了这一对称性，另附八种开关状态及实测状态闭环预测控制工程。

原式参考电压关系给出理论利用率 1。独立闭环未使三条线电压基波同时达到 1 ± 0.002。表 II 权重 9.9 与正文 0.10 均已试算。原开关损耗、初值、负载中点接法、测量与固件时序不完整；该矩阵反例不足以判定原样机失效。

Figures 1 and 3, physical three-MOSFET network, eight switch states, equal 30 µF coupling capacitors, equal 1 µF output capacitors, L1=L2=1.2 mH, Lx=3.6 mH, 100 V supply and 50 Ω loads. Held states test symmetry. Separate closed-loop projects use measured states, a 25 µs sampling clock and the repeated-vector two-step objective.

[Paper](https://doi.org/10.1109/tie.2018.2829680) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` for the printed current rows and `python3 branch_nodal.py` for the independent physical nodal calculation. Both use the Python standard library. See [Branch exchange and scope](THEOREM.md).
