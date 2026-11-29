# Closed-loop workbench study

The accepted manuscript labels the upper blue ideal trace in Fig. 7 as current and the lower trace as voltage. We replayed all 30 Fig. 6 steps in the uncut Table I circuit and solved each step analytically. With the printed assignments the 60 s RMS distances are 5.2825 and 5.2820 in plot-axis units. Assigning voltage to the upper trace and current to the lower gives 0.0025 V and 0.0016 A. Both workbench integration grids favor this assignment.

At 200 ms one way and ρ=0.004/s, the independent observer reduces the 30–60 s physical current error from 0.331 A to 0.0021 A. With ρ=4/s that error rises to 0.623 A. Table I reports 4 ms. All five original comparisons fail under the physical observer pole interpretation. The printed gains instead closely match the target integrator-chain polynomial coefficients. The figure finding is limited to the signal labels. The 115 km hardware experiment remains outside the replay.

在作者接受稿的图 7 中，蓝色理想响应的上图标作电流，下图标作电压。按表 I 搭建未分割电路，并用独立解析解逐段计算图 6 的 30 个输入阶梯。按所印标签比对，60 s 的两路均方根差分别为 5.2825 和 5.2820 个纵轴单位。上图对应电压、下图对应电流时，均方根差分别为 0.0025 V 和 0.0016 A。两种工作台步长都支持后一种对应。

在 200 ms 单程延迟、ρ=0.004/s 的独立实现中，30–60 s 电流误差从 0.331 A 降到 0.0021 A；取 4/s 时升到 0.623 A。原表把 ρ 写成 4 ms。若把四个报告极点解释为物理状态观测器的极点，五项登记对照均未通过；所印增益接近积分链的目标多项式系数。图中信号标签的发现不构成对补偿方法或 115 km 硬件试验的否定。

Accepted manuscript, Figs. 3, 4, 6 and 7, Table I and Eqs. (12), (34) and (35). Two 1 F capacitors, a 1 H / 0.5 Ω tie, both sources with α=η=−1, a common two-second input schedule, and a 200 ms one-way nominal delay. The ideal/uncut, raw-delayed, and observer-corrected circuits run on the same workbench grid.

[Paper](https://doi.org/10.1109/tie.2018.2821618) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
For the Figure 7 cross-check, use your own copy of the OSTI accepted manuscript. Export the native waveforms with `node replay.cjs --trace-project printed-200ms-rho0p004/printed-200ms-rho0p004.peproj.json --trace-out traces`. Run `python3 analyze_release.py manuscript.pdf --traces traces` with NumPy and PyMuPDF installed. The output compares the original labels and the transposed labels against the closed-form circuit and both native grids.
