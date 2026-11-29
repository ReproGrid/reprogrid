# Closed-loop workbench study

At the Table I normalized active resistance, a three-phase switched bridge and the paper controllers reproduce the shorter strong-grid rise time of RFPSC on all four changes. The first rise is 2.96 ms versus 11.04 ms for PSC; direct readback of Fig. 6 gives 6.66 and 8.91 ms. Both numerical steps retain the ordering. The separate zero-current Eq. (19) pole-zero test also meets its original tolerance.

The original DC bus voltage, power measurement filtering and processor timing are unavailable. Independent choices are a 700 V DC source, one-carrier-period voltage average and a 2500 rad/s power filter. RFPSC still overshoots in the switched model. With the alternative 4.4 Ω Table I interpretation, PSC does not reach its first three strong-grid targets. The readback times are reported without assigning a new agreement tolerance.

按表 I 的标幺有源电阻，三相开关桥、线路电感和两套论文控制器在强网四次阶跃上均复现了 RFPSC 上升更快的结论。第一次阶跃为 2.96 ms，对照 PSC 的 11.04 ms；从原图 6 蓝色曲线读回为 6.66 和 8.91 ms。两种积分步长的排序一致。另对式 (19) 的零电流极零相消按原容差通过。

实际台架的直流母线、功率测量滤波和控制流水线未披露。独立采用 700 V 直流源、单载波周期端压均值和 2500 rad/s 功率低通。强网 RFPSC 的原生波形仍有超调；表列 4.4 Ω 换算的另一分支中，PSC 未到达前三个目标。图上时长是源图读数，没有逐点实验波形的数值通过判据。

Table I and Figs. 3–6: 400 V line-to-line, 50 Hz, 18.3 A rms, 12.6 Ω impedance base, L=1 or 0.1 pu, 8 kHz control, 4 kHz PWM. Eq. (18) sets the synchronizing gain. Fig. 3 uses L=0.5 pu and H(s)=0. Each circuit keeps the four successive power changes and the terminal-power measurement.

[Paper](https://doi.org/10.1109/tpel.2020.2970991) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
