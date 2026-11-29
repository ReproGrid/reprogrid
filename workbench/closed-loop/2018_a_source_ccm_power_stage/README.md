# Prescribed PWM and power-stage measurements

The Fig. 1 autotransformer dots, MOSFET, diode and two storage capacitors are wired explicitly. At the design point the choke sees +300 V for 8⅓ µs and −100 V for 25 µs. Both intervals give 2.0833 A ripple; Eq. (19) gives 2.7778 A. Two rational calculations check the boundary current, device conduction and capacitor charge balance. The ideal power stage meets the 150, 100 and 200 V voltage checks on both integration grids.

The counterexample concerns the two-interval choke-ripple derivation. The last expression in Eq. (12) gives 100 V with the drawn polarities; the nodes give 200 V. The prototype rating and operating load power are recorded separately. Table I ESR lowers output voltage. Magnetizing and load inductance and modulator ramp remain open. Fig. 13 frequency discrepancies and Fig. 15 initial-duty sensitivity are included. Hardware remains unverified.

按图 1 的同名端接线搭建自耦绕组、MOSFET、二极管和两只储能电容。设计点一个周期内，电感先承受 +300 V 共 8⅓ µs，随后承受 −100 V 共 25 µs。两段均给出 2.0833 A 纹波；式 (19) 给出 2.7778 A。两套有理数计算验证了边界电流、器件导通和电容电荷平衡。原参数的理想功率级在两种步长均通过 150、100 和 200 V 的三个电压对照。

反例限于两区间电感纹波的推导。式 (12) 末式按图示极性给出 100 V，节点方程给出 200 V。样机的 400 W 额定值与实际负载功率分别记录。计入表列 ESR 后电压下降；励磁电感、负载电感和调制斜坡未给出。已列出图 13 的频响偏差及图 15 的起始占空比敏感性，未验证整台硬件。

50 V, 30 kHz, D=0.25, 1.2 mH, 1:1 tapped winding, 100/220 µF. Section II current-sink limit and Table I R/ESR cases exercised separately. Fig. 13(a) comparison at D=0.1.

[Paper](https://doi.org/10.1109/tpel.2017.2756626) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
Run `python3 theorem_check.py` and `python3 winding_nodes.py` for two independent rational calculations of ripple, diode conduction and capacitor charge balance. See [Derivation and scope](THEOREM.md).
