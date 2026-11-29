# Closed-loop workbench study

A switched three-phase bridge, shaft-coupled PMSM and predictive sliding-mode torque controller execute the Fig. 5 reversal from +8.1 to −8.1 N·m at 150 ms. Across 3,754 phase-A gate periods the mean is 79.888 µs (79.900 µs at half step), within the registered 80 ± 5 µs target. Mean torque before and after reversal is +8.103 and −8.099 N·m.

The 80 µs set point also appears in Fig. 10. The dynamometer load/speed trace and duty-meter dynamics are unavailable. The independent drive uses zero external load, ideal switches, preceding-cycle duty measurement and 0.5 µs edge quantization. Peak electrical speed is 693 rad/s against the figure's roughly 600 rad/s. Fixed-band and pointwise bench waveforms remain open.

在工作台搭建三相开关桥、带转轴的永磁电机和预测滑模转矩控制器，按图 5 在 150 ms 将 +8.1 N·m 切到 −8.1 N·m。A 相门极的 3754 个周期均值为 79.888 µs，半步长为 79.900 µs，均满足已登记的 80 ± 5 µs 目标。切换前后平均转矩分别为 +8.103 和 −8.099 N·m。

目标周期与图 10 共有，实测台架转速、负载轨迹和占空比计量电路的传递细节缺失。模拟采用零外加负载、理想开关、上一周期实测占空比和 0.5 µs 边沿量化，电角速度峰值为 693 rad/s，原图约 600 rad/s。固定带宽和台架的逐点波形仍待对照。

Fig. 5 simulated +/-8.1 N m reversal over 0.30 s. Table I two-level 350 V bridge and electromechanical surface PMSM. Published predictive switching uses 5 µs current samples and 125 µs equivalent-control band updates. The 80 µs target is shared with Fig. 10; the latter's dynamometer trajectory is unavailable.

[Paper](https://doi.org/10.1109/tie.2017.2745469) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
