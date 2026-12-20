# Closed-loop workbench study

Three-phase average bridges and physical filter and grid R–L branches close the VSG at the reported 10 kHz controller clock, with Eq. (23) virtual-inductance power feedback and an incremental-offset comparison. All three Fig. 3 stability classifications at Rg=0.8, 1.2 and 1.6 Ω agree. Fifteen editable circuits meet the independent numerical and solver-refinement checks.

Fig. 3 uses the 8.8 mH line from Fig. 6(a) and an inferred 314 rad/s power LPF. At Lv=4.4 mH and 157 rad/s the oscillation grows; the sampled-model boundary is about 164.354 rad/s. Absolute power-difference feedback changes the physical P/Q equilibrium in the Table II sensitivity, while an incremental-offset implementation restores the reference. The 17.6 mH absolute branch misses the internal mixed-mode slope tolerance and is excluded. Original offsets, LPF, event timing, PWM and bench recordings remain open.

三相平均桥、物理滤波及电网 R–L 支路闭合 VSG，按原 10 kHz 时钟接入式 (23) 虚拟电感功率前馈和增量偏置对照。图 3 的 Rg=0.8、1.2、1.6 Ω 稳定性符号三项均与原文一致。15 个工程通过独立数值及步长检查。

图 3 Lg 取图 6(a) 的 8.8 mH，原 LPF 假设 314 rad/s；Lv=4.4 mH、157 rad/s 时频偏包络增长，截止边界约 164.354 rad/s。表 II 的绝对功率差实现改变物理 P/Q 工作点，扣除稳态模型偏置的增量对照可恢复参考。17.6 mH 绝对分支混合模态斜率超内部容差，暂缓该工程。原偏置、LPF、切换时序、PWM 和硬件录波待验。

Table I: 700 V DC, 380 V line-line RMS, 314 rad/s, 4.4 mH/0.1 Ω filter, Jp=0.01, Dp=172.7, Jq=5. Physical 8.8 mH grid inductors and the reported 10 kHz control. A separate R–L model-pair power correction retains measured electrical feedback. Common 100 µs control clock and 2.5/1.25 µs electrical grids (1.25/0.625 µs for the Rg=1.6 Ω case). Declared 8 mrad perturbation and Table II resistance and Lv transitions. Run python3 analyze_release.py protocol.json --independent-only with NumPy and SciPy for the sampled recurrence, cutoff boundary and exact stationary power identity.

[Paper](https://doi.org/10.1109/TIE.2022.3148749) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
