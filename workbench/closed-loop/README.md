# Power circuits and controllers · 功率电路与控制器

Open a study for the editable power circuit, original comparison conditions, replay records and result figure. Studies with feedback include the implemented controller. 每项研究均提供可编辑功率电路、原文对照工况、复跑记录和结果图。涉及反馈控制的论文另附控制器实现。

## 2017 aircraft dc droop

Closing the current loop around the physical 9.7 Ω resistor adds R/L to the linear coefficient of the normalized characteristic polynomial. For gains from Eq. (12), Eq. (11) predicts a complex pair while the loaded circuit has two real poles. A 0.2 A step distinguishes the responses; resistor-voltage feedforward recovers the displayed response. Two active rectifiers and the buck are also replayed over the nine-second Fig. 14 sequence and in switched device tests.

按图 4、5 将 9.7 Ω 电阻接回电流环，特征多项式的一次项增加 R/L。按式 (12) 设计的一组增益，式 (11) 预测共轭极点，实际负载电路却有两个负实极点。0.2 A 指令阶跃可区分两种响应；加入电阻电压前馈后可恢复所印响应。另在工作台搭出两台三相有源整流器与降压负载，按图 14 运行 9 秒，并用器件开关模型复核各功率平台。

[Paper](https://doi.org/10.1109/tie.2017.2711552) · [Results and limitations](2017_aircraft_dc_droop/README.md) · [Editable circuit and results](2017_aircraft_dc_droop/native-projects.zip)

## 2017 dc microgrid robust cpl

A ten-bus star tests the line coefficient printed after Eq. (4). The resulting 40-state model admits a strict Lyapunov certificate over an independent load-gain box. With the capacitor KCL in Eq. (3), the same operating point has two right-half-plane poles. The predicted growth rate is +10.47/s and the measured rate is about +10.44/s. The original eight- and nine-bus droop networks replay Figs. 4, 5, 7 and 8 at their published times.

十母线星形网络给出了式 (4) 后线路系数的反例。按所印系数组装，40 状态系统在独立负载扰动区间内有严格李雅普诺夫证书。用式 (3) 的电容电流平衡后，同一工作点出现一对右半平面极点，增长率约 +10.47/s，工作台测得约 +10.44/s。另搭建原八、九母线的电路和下垂控制器，按原时间重跑图 4、5、7、8。

[Paper](https://doi.org/10.1109/tpwrs.2017.2697765) · [Results and limitations](2017_dc_microgrid_robust_cpl/README.md) · [Editable circuit and results](2017_dc_microgrid_robust_cpl/native-projects.zip)

## 2017 four dgu sliding mode voltage

Four three-phase LC-filtered DGUs and four RL lines close the local voltage loops. The DGU2 reference changes at 40 ms and DGU4 load changes at 60 ms. All four sliding-mode windows and both held-out cascaded-PI windows with zero outer integrator preload meet their registered tolerances.

四台 DGU 的三相滤波器和四条实际 RL 线路接入本地电压反馈。按原文在 40 ms 改变 DGU2 的参考电压、60 ms 改变 DGU4 的负荷。SSOSM 的四个读图时间窗及零外环积分初态的串级 PI 两个留出时间窗，均在原容差内。

[Paper](https://doi.org/10.1109/tie.2017.2694346) · [Results and limitations](2017_four_dgu_sliding_mode_voltage/README.md) · [Editable circuit and results](2017_four_dgu_sliding_mode_voltage/native-projects.zip)

## 2017 two boost dc synchronverter

Two averaged boost stages with 2 mH chokes, 500 µF capacitors and unequal R–L feeders close both inner PI loops and the local frequency/reactive-power feedback. At 0.7/1.7 s load insertions, source-1 median currents reached 4.807/7.367 A; the first frequency drop was 0.572 Hz. Under the stated quadrature estimator all six Fig. 6/8 comparisons passed at 5 and 2.5 µs, with 392.1–408.4 V at the source terminals and positive choke currents.

两路平均升压级接入 2 mH、500 µF 与不对称 R–L 馈线，以各自本地测量驱动双 PI 和频率/无功反馈。0.7、1.7 s 两次投切后，支路 1 的窗口电流为 4.807、7.367 A，首阶频降 0.572 Hz。选定的正交估计器下，图 6、8 登记的六项在 5、2.5 µs 步长均通过；两台端电压始终介于 392.1–408.4 V，电感电流保持为正。

[Paper](https://doi.org/10.1109/tpel.2016.2632441) · [Results and limitations](2017_two_boost_dc_synchronverter/README.md) · [Editable circuit and results](2017_two_boost_dc_synchronverter/native-projects.zip)

## 2017 two vector pmsm mpcc

Four controllers drive the same physical three-phase inverter and PMSM, including two predictive two-vector implementations and an independent deadbeat SVM baseline. All four meet the registered speed and torque checks at 150 and 1500 rpm. At 256 gate ticks per control period and 150 rpm, the voltage-projection two-vector controller reduces total current distortion from about 18.99% to 2.25%, versus 19.72% and 2.12% in Fig. 6. All four startup and load-step trajectories were replayed.

四种控制接入同一台工作台三相逆变器和永磁电机，包括两种双矢量控制及独立的无差拍空间矢量调制。四种控制在 150 和 1500 rpm 的额定转矩工况均通过原工作点判据。将门极时钟分为 256 份时，150 rpm 的电压投影双矢量将电流总畸变从约 18.99% 降至 2.25%，原图为 19.72% 和 2.12%。另复跑了四种启动与加载波形。

[Paper](https://doi.org/10.1109/tia.2017.2690998) · [Results and limitations](2017_two_vector_pmsm_mpcc/README.md) · [Editable circuit and results](2017_two_vector_pmsm_mpcc/native-projects.zip)

## 2018 a source ccm power stage

The Fig. 1 autotransformer dots, MOSFET, diode and two storage capacitors are wired explicitly. At the design point the choke sees +300 V for 8⅓ µs and −100 V for 25 µs. Both intervals give 2.0833 A ripple; Eq. (19) gives 2.7778 A. Two rational calculations check the boundary current, device conduction and capacitor charge balance. The ideal power stage meets the 150, 100 and 200 V voltage checks on both integration grids.

按图 1 的同名端接线搭建自耦绕组、MOSFET、二极管和两只储能电容。设计点一个周期内，电感先承受 +300 V 共 8⅓ µs，随后承受 −100 V 共 25 µs。两段均给出 2.0833 A 纹波；式 (19) 给出 2.7778 A。两套有理数计算验证了边界电流、器件导通和电容电荷平衡。原参数的理想功率级在两种步长均通过 150、100 和 200 V 的三个电压对照。

[Paper](https://doi.org/10.1109/tpel.2017.2756626) · [Results and limitations](2018_a_source_ccm_power_stage/README.md) · [Editable circuit and results](2018_a_source_ccm_power_stage/native-projects.zip)

## 2018 dc microgrid cpl fold

Four feedback-controlled buck converters drive the ten-node network. After a half-to-full load ramp, all twelve Table II voltages meet the original ±0.01 V band. The Case 6 step recovers; Case 7 crosses the low-voltage guard at about 55.12 ms. Independent elimination of Eq. (39) gives a high-voltage example in which Eq. (42) predicts one positive real pole while both current-state poles decay.

四台降压变换器接入十节点网络。两种参考电压下，从半负载升至额定负载后，六个负载端的电压共 12 项均通过原定 ±0.01 V 容差。原工况 6 的负载阶跃后电压恢复，工况 7 在约 55.12 ms 跨过低压判读界限。对公开稿式 (39) 独立消元，可构造一个高压工作点，使式 (42) 判出一个正实根，而电流状态模型的两根均衰减。

[Paper](https://doi.org/10.1109/tpwrs.2018.2849974) · [Results and limitations](2018_dc_microgrid_cpl_fold/README.md) · [Editable circuit and results](2018_dc_microgrid_cpl_fold/native-projects.zip)

## 2018 dc newton convergence

The native 21-bus feeder, bidirectional converters and a separate bus-by-bus Newton solver converge from a flat start in master and island operation. In a second connected three-node island, the displayed conditions (9)–(13) hold, yet the first Newton iterate is exactly zero. The next current evaluation is undefined. The physical port settles at 0.366025 pu. Two rational calculations and native measurements independently check the result.

工作台中搭建了原 21 节点馈线、双向变换器和独立的逐节点牛顿求解电路。主从和孤岛工况都从平坦初值收敛。另一个三节点孤岛满足公开稿式 (9)–(13) 所印条件，第一次牛顿迭代却精确落到 0，下一步的电流方程无定义；同一物理电路的正平衡电压为 0.366025 pu。两套有理数计算和工作台测量可独立复核。

[Paper](https://doi.org/10.1109/tpwrs.2018.2820430) · [Results and limitations](2018_dc_newton_convergence/README.md) · [Editable circuit and results](2018_dc_newton_convergence/native-projects.zip)

## 2018 derivative droop virtual impedance poles

A three-phase bridge, LC filter, RL feeder and Fig. 2 feedback realize all six Table II cases. The native waveforms match 1 of the twelve reduced-pole components within the original tolerances. Independently evaluating the reduced Eq. (33) gives 11/12. Positive reactive derivative destabilizes Case 3 and negative derivative restores decay in Case 4.

用三相平均桥、LC 滤波、RL 馈线和图 2 双环完成表 II 六工况。按原容差，把实测无功模态与原降阶根比较，12 个分量中 1 个通过；按原式 (33) 独立计算为 11/12。图示参数下，正无功导数使案例 3 不稳定，负导数使案例 4 衰减。

[Paper](https://doi.org/10.1109/tsg.2017.2717869) · [Results and limitations](2018_derivative_droop_virtual_impedance_poles/README.md) · [Editable circuit and results](2018_derivative_droop_virtual_impedance_poles/native-projects.zip)

## 2018 four der event triggered restoration

Four inverters supply two loads. Secondary control starts at 2 s. Load 2 disconnects at 7 s and returns at 12 s. Only the periodic baseline in Table II is scored. DG1 sends frequency every 5 ms. Both electrical steps give 800 sends on (2, 6] s against 799 reported, within the archived ±1 count. Excluding both endpoints gives 799.

四台逆变器经线路接入两组负荷。2 s 启动二次控制，7 s 切除负荷 2，12 s 恢复。仅核对表 II 的定期通信基准。DG1 每 5 ms 发送一次频率，两种电气步长在 (2, 6] s 均发送 800 次，原表 799 次，归档容差 ±1 次。两端都不计时为 799 次。

[Paper](https://doi.org/10.1109/tii.2017.2784561) · [Results and limitations](2018_four_der_event_triggered_restoration/README.md) · [Editable circuit and results](2018_four_der_event_triggered_restoration/native-projects.zip)

## 2018 ipmsm independent phase current

The four original PWM subregions produce exactly 6, 6, 6 and 4 leg commutations, on both time steps. In a separate 500 rpm test, samples from a single DC-link shunt feed the HF sequence angle estimator and the current loop. Mean torque is 15.429 N·m and electrical angle RMS error is 0.176 rad.

四个原 PWM 子区域的真实三桥臂换相数分别为 6、6、6、4，正常和半步长均逐项精确匹配。500 rpm 独立试验由直流母线单分流器采样，经正负序高频估角和电流反馈驱动；平均电磁转矩 15.429 N·m，相位估计均方根误差 0.176 电弧度。

[Paper](https://doi.org/10.1109/tie.2017.2767542) · [Results and limitations](2018_ipmsm_independent_phase_current/README.md) · [Editable circuit and results](2018_ipmsm_independent_phase_current/native-projects.zip)

## 2018 lcl zoh robustness

An editable three-phase switching bridge, LCL filter, grid branch and sampled current regulator reproduce the core operating conditions. Table VI resonances measure about 2511.8, 2335.1 and 3978.4 Hz, within the registered 10 Hz gate on both grids. PCC feedforward damps the Filter I insertion transient and the Filter II 2.5-to-5 A step. It increases oscillations in Filter III.

搭建三相开关桥、LCL 滤波器、电网支路和采样电流控制。表 VI 三组谐振频率复算约 2511.8、2335.1、3978.4 Hz，两种步长均通过原定 ±10 Hz。滤波器 I 接入电感后出现振荡，开启 PCC 前馈后衰减。滤波器 II 的 2.5→5 A 阶跃中前馈降低了振荡，滤波器 III 开启前馈后振荡增长。

[Paper](https://doi.org/10.1109/tpel.2017.2784685) · [Results and limitations](2018_lcl_zoh_robustness/README.md) · [Editable circuit and results](2018_lcl_zoh_robustness/native-projects.zip)

## 2018 parallel pwm sideband

Two switched three-phase bridges feed separate LCL filters with their carriers 180° apart. With −3400 and −2700 Hz probes, the differential grid current peaks at −2650 and −3350 Hz on both grids. The conjugate coordinates in Eq. (4) give 2650 and 3350 Hz. The archived 0 Hz criterion requires exact agreement of these derived indices. The 0.2 s window resolves 5 Hz bins.

两台三相开关桥各接 LCL 滤波器，载波相差 180°。以 −3400 和 −2700 Hz 注入微扰，两套步长均从网侧差动电流检出 −2650 和 −3350 Hz。按式 (4) 的共轭坐标换算，分别为 2650、3350 Hz，与归档推导的两个频率索引完全相符。相干窗为 0.2 s，频格间隔 5 Hz。原容差 0 Hz 仅指索引必须相同。

[Paper](https://doi.org/10.1109/tpel.2017.2731313) · [Results and limitations](2018_parallel_pwm_sideband/README.md) · [Editable circuit and results](2018_parallel_pwm_sideband/native-projects.zip)

## 2018 pmsm fixed period smc

A switched three-phase bridge, shaft-coupled PMSM and predictive sliding-mode torque controller execute the Fig. 5 reversal from +8.1 to −8.1 N·m at 150 ms. Across 3,754 phase-A gate periods the mean is 79.888 µs (79.900 µs at half step), within the registered 80 ± 5 µs target. Mean torque before and after reversal is +8.103 and −8.099 N·m.

在工作台搭建三相开关桥、带转轴的永磁电机和预测滑模转矩控制器，按图 5 在 150 ms 将 +8.1 N·m 切到 −8.1 N·m。A 相门极的 3754 个周期均值为 79.888 µs，半步长为 79.900 µs，均满足已登记的 80 ± 5 µs 目标。切换前后平均转矩分别为 +8.103 和 −8.099 N·m。

[Paper](https://doi.org/10.1109/tie.2017.2745469) · [Results and limitations](2018_pmsm_fixed_period_smc/README.md) · [Editable circuit and results](2018_pmsm_fixed_period_smc/native-projects.zip)

## 2018 pmsm hfi initial position

At 45° standstill the Table I terminal-current norm gives 0.7538, against 1.0660 on the right of Eq. (15). Independent exact checks give a factor of √2. With Fig. 8 PI gains, a 1 Hz shaft dither gives -4.78 dB from the current norm and -3.01 dB after correcting its gain. The source curve gives about -2.98 dB. From a 3.1° initial error the 20 ms criterion is met with 2.84° remaining.

表 I 电机在 45° 停转时，由端电流算得检测量幅值 0.7538，式 (15) 右式为 1.0660。两种独立推导给出固定的 √2 倍率差。图 8 的 PI 在 1 Hz 转轴摆动下，原电流归一化给出 -4.78 dB，补偿倍率后为 -3.01 dB，原图约 -2.98 dB。真实初差 3.1° 时，20 ms 检测判据满足时仍差 2.84°。

[Paper](https://doi.org/10.1109/tpel.2017.2773094) · [Results and limitations](2018_pmsm_hfi_initial_position/README.md) · [Editable circuit and results](2018_pmsm_hfi_initial_position/native-projects.zip)

## 2018 psc transient

Type I gives measured terminal angles of 26.428° / 60.505° before and after opening and 26.425° / 60.476° on the finer grid. Both meet ±0.05° below the 1.8 pu current limit. The original per-unit Type II static model gives 108.195° and 0.58027 s. Full circuits cover 0.5 s, 0.7 s and uncleared faults with power and angle windows read from Figs. 9–10.

工况 I 用变流器、电压反馈和两条实体支路测得开断前后相角 26.428° / 60.505°，半步长 26.425° / 60.476°，均通过原 ±0.05°，电流低于 1.8 pu。工况 II 的原标幺静态模型给出 108.195° 和 0.58027 s。完整电路分别复跑了 0.5 s、0.7 s 和持续故障，并核对了图 9、10 的功率与相角。

[Paper](https://doi.org/10.1109/tie.2018.2875669) · [Results and limitations](2018_psc_transient/README.md) · [Editable circuit and results](2018_psc_transient/native-projects.zip)

## 2018 q axis impedance reshaping

At the Table I gain of −0.1 A/V, the 10 Hz resistance improves and the printed loop still has a negative real pole in [−1.1845, −1.1844]. Two exact derivations certify it. A measured-PCC and inductor-current feedback circuit reproduces alternating growth near −1.185 per sample on both grids. Separate three-phase averaged and switched bridges test sampling sensitivity.

原表 Kqf＝−0.1 A/V 改善 10 Hz 阻抗实部，但按原式计算，闭环在 −1.1845 至 −1.1844 之间仍有一个负实极点。两个有理数推导均通过核验。工作台用实测 PCC 和电感电流闭环复现了相邻采样点交替增长，两种步长的倍率约 −1.185。另装入三相平均桥与实际 PWM 桥做时序核对。

[Paper](https://doi.org/10.1109/tpel.2017.2777972) · [Results and limitations](2018_q_axis_impedance_reshaping/README.md) · [Editable circuit and results](2018_q_axis_impedance_reshaping/native-projects.zip)

## 2018 six phase induction virtual mpc

Six physical switch legs and two isolated winding stars couple to one induction rotor. At 100/200 µs the large-vector fraction from gate-command clocks is 0.73202/0.73196, yielding ideal command-vector magnitude reductions of 7.1804%/7.1822%. Both satisfy the Fig. 4 tolerances of 0.73 ± 0.005 and 7.2 ± 0.05 percentage points. Terminal voltage projections including 4 µs dead time fall by 11.34%/9.59%.

六条真实开关桥臂和两个独立星点通过相绕组耦合到共同感应转子。100/200 µs 时实测数字门控大矢量时间占比为 0.73202/0.73196，按该时间积分的理想指令幅值降低 7.1804%/7.1822%；均在图 4 登记的 0.73 ± 0.005 和 7.2 ± 0.05 个百分点内。4 µs 死区下端子实际电压投影分别降低 11.34%/9.59%。

[Paper](https://doi.org/10.1109/tie.2017.2714126) · [Results and limitations](2018_six_phase_induction_virtual_mpc/README.md) · [Editable circuit and results](2018_six_phase_induction_virtual_mpc/native-projects.zip)

## 2018 smart cells decentralized balancing

Each of three series battery cells detects switching edges from its own inductor voltage. Under the degree-scaled discrete update, 1024 gate ticks per period give a final 26.05 mA RMS current ripple and 7.45 mV peak-to-peak voltage on both integration grids, within 26 ± 4 mA and 6 ± 2 mV. Independently interpreting the Fig. 7 angles as carrier advance gives 25.94 mA and 5.77 mV from the full harmonic spectrum.

三节串联电池各用自身电感电压识别开关边沿。将图 6 离散更新量按度换算时，1024 个门极时钟格的末段电流纹波为 26.05 mA RMS，电压纹波为 7.45 mV 峰峰值，两种积分步长均落在原登记的 26 ± 4 mA、6 ± 2 mV 内。独立傅里叶法将图 7 的角度解释为载波超前时，得到 25.94 mA 和 5.77 mV。

[Paper](https://doi.org/10.1109/tpel.2017.2664922) · [Results and limitations](2018_smart_cells_decentralized_balancing/README.md) · [Editable circuit and results](2018_smart_cells_decentralized_balancing/native-projects.zip)

## 2018 vsg battery uc allocation

A 3% load step on the 1 kW island gives a 49.8376 Hz frequency nadir, a 378.43 V physical rail nadir and a 0.3008 s capacitor inertia constant. All three registered comparisons pass on both grids. The capacitor supplies 29.27 W in the first 50–170 ms and the battery supplies an additional 30.08 W at 15–16 s.

在 1 kW 岛网中合上 3% 负荷，实接的双向电池支路、3.76 mF 超容、三相平均桥及反馈控制给出频率最低 49.8376 Hz、母线最低 378.43 V、超容惯量 0.3008 s，两步长均通过三个原登记对照。负荷切入后 50–170 ms 超容平均增供 29.27 W，15–16 s 电池增供 30.08 W。

[Paper](https://doi.org/10.1109/tpel.2017.2759256) · [Results and limitations](2018_vsg_battery_uc_allocation/README.md) · [Editable circuit and results](2018_vsg_battery_uc_allocation/native-projects.zip)

## 2018 washout secondary equivalence

Three average bridges, LCL filters and two feeders close the Table I PI and outer loops. In Fig. 11 the largest frequency offset among three DGs at 4 s is about 0.000112 Hz, within the original ±0.01 Hz gate. Independently implemented instantaneous local PI and generalized washout give closely matching traces with the Fig. 13 unequal loads. Feeder switching and load sensitivities are included.

三台原生平均桥、LCL 和双馈线接入表 I 内外环。图 11 加载后 4 s 三机最大频偏约 0.000112 Hz，在登记的 ±0.01 Hz 内。图 13 不等负荷下，独立实现的即时本地 PI 与广义洗出控制给出接近相同的三机波形。另提供馈线分合和电感敏感性工程。

[Paper](https://doi.org/10.1109/tsg.2017.2647958) · [Results and limitations](2018_washout_secondary_equivalence/README.md) · [Editable circuit and results](2018_washout_secondary_equivalence/native-projects.zip)

## 2019 asd unbalance dc capacitor damage

For a constant 500 h exposure, the published lifetime and nonlinear-damage laws give damages of 1/1600 and 1/400 at 85 and 95 °C. The inverse in Eq. (10) maps this +10 °C change to −10 ln(4) °C, strictly between −13.863 and −13.862 °C. At a single unchanged temperature, doubling exposure also changes the printed inverse. Two exact tests isolate the temperature-recovery step of the workflow.

同为 500 h 恒定应力，按原寿命式和非线性损伤式，85 与 95 °C 分别产生 1/1600 和 1/400 的损伤。式 (10) 将实际 +10 °C 的温差算成 −10 ln(4) °C，严格落在 −13.863 至 −13.862 °C。保持温度相同、仅将时长加倍，也会改变式 (10) 的回算温度。这两项严格检验定位到流程中的等效热点温度反解。

[Paper](https://doi.org/10.1109/TPEL.2018.2863701) · [Results and limitations](2019_asd_unbalance_dc_capacitor_damage/README.md) · [Editable circuit and results](2019_asd_unbalance_dc_capacitor_damage/native-projects.zip)

## 2019 dc fuzzy sliding droop

The printed conditions of Theorem 2 in the accepted manuscript do not guarantee finite-time reaching. Even with CB=+1, the paper’s gains 13 and 1.3, bound D=1 and constant disturbance −1, the nonzero surface −7/130 is invariant. With an allowed negative orientation the surface grows away from zero. Two independently executable exact checks and six native RL feedback runs are provided.

经原文接受稿式 (25)、(36) 核对，定理 2 所列条件不足以保证有限时间到达。即使 CB=+1，采用论文增益 13 和 1.3、扰动界 D=1 和恒定扰动 −1，非零滑模变量 −7/130 可恒定不变。另一个 CB=−1 的允许例子沿远离滑模面的方向增长。两个有理数证明均可独立运行，六组原生 RL 闭环工程验证了数值轨迹。

[Paper](https://doi.org/10.1109/tsg.2018.2797127) · [Results and limitations](2019_dc_fuzzy_sliding_droop/README.md) · [Editable circuit and results](2019_dc_fuzzy_sliding_droop/native-projects.zip)

## 2019 dc pnp cluster

Eight averaged converters and four R–L links connect four microgrids. Local voltage/current feedback and integral states use the original gains. The four Fig. 6 current-reference steps produced a maximum node-voltage excursion of 0.05738 V at both steps, within the registered 0.05 ±0.02 V. Final current setpoints were 2.5, 3.5, 1.5 and 5.5 A.

四组微网、八个平均变换器与四段 R–L 馈线按原文接线，分别反馈电压、电流及误差积分。按图 6 的四次电流给定值阶跃，最大节点电压偏差 0.05738 V，半步长 0.05738 V；原文约 0.05 V，登记容差 ±0.02 V。末态四路受控电流跟踪 2.5、3.5、1.5、5.5 A。

[Paper](https://doi.org/10.1109/TPWRS.2018.2884876) · [Results and limitations](2019_dc_pnp_cluster/README.md) · [Editable circuit and results](2019_dc_pnp_cluster/native-projects.zip)

## 2019 five der stochastic secondary

Use Fig. 7 with DG4 and its communication links offline from 3 to 3.5 s. DG5 loses the reference path in G1 and receives directly from DG3 in G2. The two derived graph targets are 1 and 0 unpinned modes. The 100 and 50 µs electrical grids both give 1 and 0 at zero archived tolerance. Keeping the relay leaves zero in either graph.

按图 7 接线，假设 DG4 在 3 至 3.5 s 同时断开电路和通信。G1 中 DG5 失去参考路径，G2 中 DG3 直接发送给 DG5。两个原图推导值为 1 和 0 个未钉扎模式。100 和 50 µs 电气步长均复算得 1 和 0，归档容差为 0。保留 DG4 通信中继时两图均为 0。

[Paper](https://doi.org/10.1109/tsg.2018.2834951) · [Results and limitations](2019_five_der_stochastic_secondary/README.md) · [Editable circuit and results](2019_five_der_stochastic_secondary/native-projects.zip)

## 2019 four dc nanogrid adaptive droop

Four isolated bidirectional switching ports, 500 µH chokes and 10 kHz PWM implement the Fig. 2 SOC-dependent current droop. Starting from the 48 V pre-event state, switching in 500 W gave 47.264 V and 4.178, 4.875, 5.554, 6.238 A at the four battery ports in the 40–50 ms window. All five registered Fig. 3 tests passed at 1 and 0.5 µs.

四组隔离双向开关端口、500 µH 电感、10 kHz PWM 和 SOC 自适应下垂按图 2 联动。由原图投切前的 48 V 工作点投入 500 W 后，40–50 ms 平均母线为 47.264 V，四路电池侧电流为 4.178、4.875、5.554、6.238 A。五个登记指标在 1 与 0.5 µs 步长都通过。

[Paper](https://doi.org/10.1109/TPEL.2018.2828538) · [Results and limitations](2019_four_dc_nanogrid_adaptive_droop/README.md) · [Editable circuit and results](2019_four_dc_nanogrid_adaptive_droop/native-projects.zip)

## 2019 hil broadband frequency measurement

Three original injection protocols excite a physical three-phase 2 mH network and closed controls. The measured PLL crosses at 19.682 Hz with 65.495° phase margin; five of six registered checks pass on both grids. At 19.541 Hz the five-period continuous phase is −114.65°, whereas the principal fifth root gives +29.35°, a 144° branch difference.

依图 10 在一组三相、2 mH 的原生闭环电路进行 PLL、端口和正交电流环三类注入。两种步长下 PLL 交越为 19.682 Hz、相位裕量 65.495°，六项预登记对照通过五项。实测五周期在 19.541 Hz 的连续相位为 −114.65°；对复数乘积直接取主五次根得到 +29.35°，相差 144°。

[Paper](https://doi.org/10.1109/tie.2018.2860543) · [Results and limitations](2019_hil_broadband_frequency_measurement/README.md) · [Editable circuit and results](2019_hil_broadband_frequency_measurement/native-projects.zip)

## 2019 nonlinear dc droop load sharing

Two voltage-sensing controlled source ports implement the elliptic droop law with an explicit feeder. The 380 V crossing gives summed output utilization 1.9718 pu, within the published 1.96 ±0.025 pu at both steps. Scope is the Fig. 11 elliptic characteristic.

按图 10 搭建两路感测端电压的受控功率端口与实际馈线电阻。图 11 的椭圆下垂在母线降至 380 V 时得到总利用率 1.9718 pu，两个步长均满足原登记值 1.96 ±0.025 pu。

[Paper](https://doi.org/10.1109/tpel.2019.2893686) · [Results and limitations](2019_nonlinear_dc_droop_load_sharing/README.md) · [Editable circuit and results](2019_nonlinear_dc_droop_load_sharing/native-projects.zip)

## 2019 pmsg 36slot winding force orders

The five original 36-slot dual-layer layouts are wired tooth by tooth. The 40-pole generator’s three measured winding EMFs give 0.9452136366 at both solver steps, within 0.945214 ± 0.0000005. The other four layouts are reported separately. Table III frequencies correspond to 32.032 electrical Hz, or 192.192 rpm for the 20-pole generator; the separate 150 rpm rating implies 25 Hz.

原图五套 36 槽双层绕组已逐槽搭建。40 极机从三相端口感应电势得到绕组系数 0.9452136366，正常与半步长均达到 0.945214 ± 0.0000005；另四种极数也逐项列出。表 III 的频率对应 32.032 Hz 电频，即 20 极机 192.192 rpm；额定 150 rpm 对应 25 Hz。

[Paper](https://doi.org/10.1109/tte.2018.2886429) · [Results and limitations](2019_pmsg_36slot_winding_force_orders/README.md) · [Editable circuit and results](2019_pmsg_36slot_winding_force_orders/native-projects.zip)

## 2019 remote hil delay observers

The accepted manuscript labels the upper blue ideal trace in Fig. 7 as current and the lower trace as voltage. We replayed all 30 Fig. 6 steps in the uncut Table I circuit and solved each step analytically. With the printed assignments the 60 s RMS distances are 5.2825 and 5.2820 in plot-axis units. Assigning voltage to the upper trace and current to the lower gives 0.0025 V and 0.0016 A. Both workbench integration grids favor this assignment.

在作者接受稿的图 7 中，蓝色理想响应的上图标作电流，下图标作电压。按表 I 搭建未分割电路，并用独立解析解逐段计算图 6 的 30 个输入阶梯。按所印标签比对，60 s 的两路均方根差分别为 5.2825 和 5.2820 个纵轴单位。上图对应电压、下图对应电流时，均方根差分别为 0.0025 V 和 0.0016 A。两种工作台步长都支持后一种对应。

[Paper](https://doi.org/10.1109/tie.2018.2821618) · [Results and limitations](2019_remote_hil_delay_observers/README.md) · [Editable circuit and results](2019_remote_hil_delay_observers/native-projects.zip)

## 2019 starter generator phil bandwidth

The Table I R–L branches, two average bridges and measured-current feedback reproduce the frozen q-axis current-loop design in Fig. 11 and Section IV. The 350 Hz and 1100 Hz settings yield 349.92 Hz and 1097.42 Hz within the registered ±3 Hz and ±5 Hz. With the 1100 Hz emulator connected, CUT crossover is 362.96 Hz, 3.73% from the replayed original-machine value and within the registered ±5%.

将表 I 的 R–L 支路、双平均桥和实测电流反馈接入工作台，核对 Fig. 11 与 §IV 的冻结 q 轴电流环。设计值 350 Hz 和 1100 Hz 分别测得 349.92 Hz 和 1097.42 Hz，均满足预登记的 ±3 Hz、±5 Hz。1100 Hz 模拟器接入后，被测变流器交越为 362.96 Hz，偏离原机复算值 3.73%，在预登记的 ±5% 内。

[Paper](https://doi.org/10.1109/TTE.2018.2881052) · [Results and limitations](2019_starter_generator_phil_bandwidth/README.md) · [Editable circuit and results](2019_starter_generator_phil_bandwidth/native-projects.zip)

## 2019 three switch inverter zoh prediction

Mode 1 of Fig. 1 must give identical current derivatives in identical output branches at a symmetric initial state. Row 5, column 2 of Eq. (12) in the public author manuscript is zero. At 100 V and zero parasitics the two printed slopes are 83,333 and 166,667 A/s. An independent nodal calculation gives equal slopes in all 18 finite-resistance and load cases. Native circuits verify symmetry, all eight switching states and measured-state closed-loop prediction.

图 1 的两条相同输出支路在 Mode 1 和对称初值下必须有相同的电流导数。作者公开稿式 (12) 第 5 行第 2 列取零，使 100 V、零寄生时预测的两支路斜率分别为 83,333 和 166,667 A/s。独立节点法在 18 组正寄生及负载条件下均得到两支路相等。原生三开关电路验证了这一对称性，另附八种开关状态及实测状态闭环预测控制工程。

[Paper](https://doi.org/10.1109/tie.2018.2829680) · [Results and limitations](2019_three_switch_inverter_zoh_prediction/README.md) · [Editable circuit and results](2019_three_switch_inverter_zoh_prediction/native-projects.zip)

## 2019 tpfs ipmsm current sampling

With Fig. 3’s two original samples and effective voltage durations, physical three-wire slopes yield −5.2017, 4.6182 and 0.5835 A against −5.20, 4.61 and 0.59 A, all within ±0.02 A. The printed Table II slopes miss phase A. The independent 66° fixed-shaft four-switch realization also meets all three targets at 512 gate ticks per period and both EM integration steps.

按图 3 原始两个采样值和有效作用时间，物理三线斜率给出三相 −5.2017、4.6182、0.5835 A，全部达到实测 −5.20、4.61、0.59 A 的 ±0.02 A。表 II 印刷斜率的 A 相超差。独立四开关电路在 66° 定轴和 512 格门信号下，也在两种积分步长达到三个原指标。

[Paper](https://doi.org/10.1109/tie.2018.2838114) · [Results and limitations](2019_tpfs_ipmsm_current_sampling/README.md) · [Editable circuit and results](2019_tpfs_ipmsm_current_sampling/native-projects.zip)

## 2019 traction impedance spectral id

A physical switch and 5-ohm load excite the three-section line. The 10 Hz, 0.5% gate has its envelope zero at 2000 Hz. The measured current valley also reaches 2000 Hz on both grids with a 16:1 ratio. A 1770 V four-quadrant rectifier with SOGI–PLL and cascaded feedback receives separate phase probes at all 150 frequencies. Independent 54/46 Hz injections predict an unseen mixed-sideband voltage with about 0.00019% relative error.

三段牵引网络由实接开关及 5 Ω 激励。原 10 Hz、0.5% 门控包络零点为 2000 Hz；16:1 变比下实际电流谷值在两步长均为 2000 Hz。实接 1770 V 四象限列车、SOGI–PLL 及电压电流双环，在 1–150 Hz 逐频进行两相位注入。54/46 Hz 使用两独立边带时，混合波形的电压预测相对误差约 0.00019%。

[Paper](https://doi.org/10.1109/tpel.2018.2836660) · [Results and limitations](2019_traction_impedance_spectral_id/README.md) · [Editable circuit and results](2019_traction_impedance_spectral_id/native-projects.zip)

## 2019 vsg parameter constraints

With source inertia, damping and grid data and zero virtual impedance, both Eq. (8) crossover bounds hold while the full model has an unstable pair near +0.646/s. Independent calculations verify the roots and the native terminal circuit measures +0.648/s free growth. A separate switched LC converter with cascaded PIs meets the two original Case 1 Fig. 5 power gates.

在论文列出的惯量、阻尼和线路参数下取零虚拟阻抗，式 (8) 两项交越条件都成立，完整模型仍有一对实部约 +0.646/s 的极点。两种独立计算核实了这对根，工作台端口电路测得自由振荡增长约 +0.648/s。另用开关桥、LC 滤波器及双 PI 重跑了图 5，工况 1 的有功峰值和末值均在原容差内。

[Paper](https://doi.org/10.1109/tpwrs.2019.2896853) · [Results and limitations](2019_vsg_parameter_constraints/README.md) · [Editable circuit and results](2019_vsg_parameter_constraints/native-projects.zip)

## 2020 complex gain rogi fll

Measured three-phase terminal voltages drive the paper’s ROGI frequency-locked loop. Its angle also controls an independent grid-following converter. When the balanced voltage halves, the complex gain gives a 1.733 Hz frequency excursion and 5.738° terminal phase error. Both integration grids meet the Table I comparisons of 1.74 ± 0.04 Hz and 5.8 ± 0.15°. The amplitude enters the specified 5% band in 16.4 ms.

实测三相端电压进入论文的 ROGI 频率锁定环，再用估计角控制独立并网桥的三相电流。平衡电压跌至 0.5 pu 时，复增益产生 1.733 Hz 的频偏和 5.738° 的端电压相角误差，两种积分步长均满足表 I 的 1.74 ± 0.04 Hz 和 5.8 ± 0.15°。电压幅值进入原 5% 误差带用时 16.4 ms。

[Paper](https://doi.org/10.1109/tie.2019.2903748) · [Results and limitations](2020_complex_gain_rogi_fll/README.md) · [Editable circuit and results](2020_complex_gain_rogi_fll/native-projects.zip)

## 2020 dc cpl hosm decoupling

Three 20 kHz boost stages, independent inductors and capacitors, two higher-order sliding-mode observers per unit and the Fig. 2 energy controller run together. At 1,000 and 950 W, the switched model gave 600.75/399.64 W and 438.11/219.52/292.62 W. All five plateau readings met ±2 W at both steps and in the averaged model.

三个 20 kHz 升压桥、各自的电感和电容、两组高阶滑模观测器与能量坐标控制按图 2 搭建。对 1 kW、950 W 两个平台，开关模型五个端口功率分别为 600.75、399.64 W 和 438.11、219.52、292.62 W。主步长、半步长及平均模型均满足原容差 ±2 W。

[Paper](https://doi.org/10.1109/TSG.2019.2923536) · [Results and limitations](2020_dc_cpl_hosm_decoupling/README.md) · [Editable circuit and results](2020_dc_cpl_hosm_decoupling/native-projects.zip)

## 2020 dc frequency injection droop

The editable model closes the frequency-injection and reactive-power outer loop with the Fig. 6 AC equivalent and physical resistive DC feeders. After the Table I Case I load step from 1.2 to 1.8 kW, the three stated coupling-filter trials and a constant-power DC sensitivity give approximately 49.1 Hz at 2.5 s. The resistor trials meet the registered 1:2 current-sharing tolerance.

按图 6 交流等效与直流实际电阻馈线闭合论文频率注入及无功耦合外环。在表 I 案例 I 的 1.2→1.8 kW 负荷变化后，三个声明的滤波截止频率及恒功率直流负载对照在 2.5 s 的共频均约 49.1 Hz，电阻负载的电流比均满足原登记 1∶2 容差。

[Paper](https://doi.org/10.1109/TSG.2019.2911213) · [Results and limitations](2020_dc_frequency_injection_droop/README.md) · [Editable circuit and results](2020_dc_frequency_injection_droop/native-projects.zip)

## 2020 dc quadratic modal roa

Four original return/escape classifications are recovered in physical coordinates at two PV operating-point assumptions. The storage returns to 300 V after 295→300 V and 1→1.3 Ω. It loses admissible duty after 285→300 V and 1.3→1 Ω; with the Table I powers the terminal settles at 209.10 V and battery output power falls below 0.002 W. The two stable transitions settle at 34.35 and 19.10 kW. Physical event classifications are counted once each; no modal-coordinate reconstruction is claimed.

两种光伏工作点假设下，物理电路均重得四种原文事件的回归或脱离分类。295→300 V、1→1.3 Ω 后储能端回到 300 V。285→300 V、1.3→1 Ω 后占空比越界触发闭锁；按表 I 功率，储能端降至 209.10 V，末段输出功率绝对值小于 0.002 W。两个稳定切换分别落在 34.35 kW 和 19.10 kW。按四个不同物理事件计数，模态变换坐标未在本电路复建。

[Paper](https://doi.org/10.1109/TSG.2020.2964583) · [Results and limitations](2020_dc_quadratic_modal_roa/README.md) · [Editable circuit and results](2020_dc_quadratic_modal_roa/native-projects.zip)

## 2020 dc secondary virtual drop

Four PWM buck stages, physical feeder inductances, local voltage/current PI loops, and the Eq. (12) secondary feedback reproduce the four resistive-load plateaux. The switched model gave 42.332, 48.000, 48.000 and 48.000 V. All fall within the original figure readouts of 42, 48, 48 and 48 V ±0.5 V at both solver steps.

四路 1.25 kHz 降压桥、馈线电感、双闭环 PI 与式 (12) 的环形二次反馈共同驱动阻性负荷。开关模型四段母线平台为 42.332、48.000、48.000、48.000 V，两个步长下均满足图 4(b) 的 ±0.5 V 容差。

[Paper](https://doi.org/10.1109/tsg.2019.2956515) · [Results and limitations](2020_dc_secondary_virtual_drop/README.md) · [Editable circuit and results](2020_dc_secondary_virtual_drop/native-projects.zip)

## 2020 ipmsm freerun square wave polarity

Where does the phase lag reach 45°? Fig. 22 gives the bandwidth and Fig. 8 gives the magnetic curve. Reconstructing the normalized observer input from three motor currents recovers PI gains of 75.40 and 56.85. Both step sizes give 11.882 Hz for the observer, inside the archived 11.9 ± 0.1 Hz band. The continuous model gives 11.8815 Hz. Starting at the shaft includes the motor and detector. The resulting 11.645 and 11.658 Hz fall outside this band.

锁相环何时滞后 45°？带宽读数来自图 22，图 8 给出磁饱和曲线。用三相绕组电流重建归一化观测器的输入，反求比例与积分增益为 75.40 和 56.85。在两个计算步长下，观测器的交点均为 11.882 Hz，符合原记录的 11.9 ± 0.1 Hz。连续模型独立计算为 11.8815 Hz。若从转轴开始测，加入电机和检波后得到 11.645 和 11.658 Hz，均在该区间外。

[Paper](https://doi.org/10.1109/tpel.2019.2958101) · [Results and limitations](2020_ipmsm_freerun_square_wave_polarity/README.md) · [Editable circuit and results](2020_ipmsm_freerun_square_wave_polarity/native-projects.zip)

## 2020 lcl pbc gain design

All four archived targets fall within tolerance. The inner loop settles in 1.039 ms with 20.78% overshoot, the middle loop in 4.459 ms, and the nominal resonance is 2652.58 Hz. A separate three-phase average bridge with a PLL and state feedback gives 12.87 to 6.44 A peak at the fundamental on the weak grid.

图 4、图 6 的设计阶跃与标称谐振共四项在原容差内。内环调节时间 1.039 ms、超调 20.78%，中环 4.459 ms，谐振 2652.58 Hz。另建三相平均桥、LCL、锁相环和反馈控制，直接测量状态时，弱电网的 A 相基波峰值从 12.87 A 降至 6.44 A。

[Paper](https://doi.org/10.1109/tpel.2019.2963200) · [Results and limitations](2020_lcl_pbc_gain_design/README.md) · [Editable circuit and results](2020_lcl_pbc_gain_design/native-projects.zip)

## 2020 pll transient stability

The native converter, sensed dq current loops, grid and adaptive PLL replay fault entry at 2.5 s and clearing at 3.1 s. Frequency and angle windows are compared with Figs. 15–16. Pre-fault current is about 0.998/0.0003 pu. For the stated low-resistance example Eq. (20) gives 1.428 Hz/s, below the specified 2.5 Hz/s floor, confirmed by two derivations and a separate RC instrument.

按 2.5 s 投入、3.1 s 切除故障，工作台重建了三相变流器、电网、dq 电流环及自适应 PLL，并对照图 15–16 的频率和相角。故障前电流约为 0.998/0.0003 pu。对文中低电阻算例，式 (20) 换算为 1.428 Hz/s，低于同段要求的 2.5 Hz/s 下界；两种推导与独立 RC 电路均支持这一结论。

[Paper](https://doi.org/10.1109/tpel.2019.2937942) · [Results and limitations](2020_pll_transient_stability/README.md) · [Editable circuit and results](2020_pll_transient_stability/native-projects.zip)

## 2020 pmarel rls switching prediction

At 700 rpm the original four-parameter RLS selects three-phase switch states. Unsaturated Table I constants require 295.33 V, whereas Fig. 4 flux curves require 166.09 V, inside the 173.21 V continuous range on a 300 V bus. With f = 0.94 the mean final dq currents are -4.411/4.064 A versus −4.42/+4.05 A. All three forgetting factors pass the registered reachability check at both time steps.

原四参数 RLS 选择三相功率桥开关矢量。700 rpm 时，表 I 未饱和常数预测需 295.33 V；按图 4 两轴饱和磁链则需 166.09 V，在 300 V 母线的 173.21 V 连续范围内。f=0.94 时末段 dq 平均电流 -4.411/4.064 A，目标 −4.42/+4.05 A。三种遗忘因子均以两步长通过登记的可达性判据。

[Paper](https://doi.org/10.1109/tie.2019.2956407) · [Results and limitations](2020_pmarel_rls_switching_prediction/README.md) · [Editable circuit and results](2020_pmarel_rls_switching_prediction/native-projects.zip)

## 2020 rc droop impedance shaping

With the Fig. 5 terminal-current sensor, the measured peak of the conventional impedance is 1.94284 times Rd, within the registered Fig. 13 analytic-curve band of 1.9 ±0.12. Exact and simplified shaping reduce the peak ratios to 1.019 and 1.036 in the same native test. The two Fig. 12(a) operating points give the same peak to five decimals. Only the conventional peak has a registered numerical target.

按图 5 的端口电流反馈，原生电路测得传统下垂阻抗峰值为 Rd 的 1.94284 倍，落在图 13 理论曲线的登记范围 1.9±0.12。精确与简化整形分别降到 1.019 和 1.036 倍。两个独立基线负荷的峰值在小数点后五位一致。仅传统下垂峰值计入登记数值对照。

[Paper](https://doi.org/10.1109/TPEL.2019.2951729) · [Results and limitations](2020_rc_droop_impedance_shaping/README.md) · [Editable circuit and results](2020_rc_droop_impedance_shaping/native-projects.zip)

## 2020 rfpsc

At the Table I normalized active resistance, a three-phase switched bridge and the paper controllers reproduce the shorter strong-grid rise time of RFPSC on all four changes. The first rise is 2.96 ms versus 11.04 ms for PSC; direct readback of Fig. 6 gives 6.66 and 8.91 ms. Both numerical steps retain the ordering. The separate zero-current Eq. (19) pole-zero test also meets its original tolerance.

按表 I 的标幺有源电阻，三相开关桥、线路电感和两套论文控制器在强网四次阶跃上均复现了 RFPSC 上升更快的结论。第一次阶跃为 2.96 ms，对照 PSC 的 11.04 ms；从原图 6 蓝色曲线读回为 6.66 和 8.91 ms。两种积分步长的排序一致。另对式 (19) 的零电流极零相消按原容差通过。

[Paper](https://doi.org/10.1109/tpel.2020.2970991) · [Results and limitations](2020_rfpsc/README.md) · [Editable circuit and results](2020_rfpsc/native-projects.zip)

## 2020 two source cpl large signal

Both native source regulators implement the measured-voltage feedback of Eq. (2). For a 20 s load insertion, 800 and 805 W settled at 30.00 and 29.02 V. At 810 and 825 W the bus crossed the 10 V model boundary. All four published stable/collapsing classifications agreed at 1 ms and 0.5 ms.

按图 3 与式 (2) 将两路输出电流接入母线电容和有损电感馈线。20 s 插入恒功率负载后，800、805 W 分别稳定到 30.00、29.02 V；810、825 W 降至模型规定的 10 V 边界。四种稳态分类在 1 ms 与 0.5 ms 步长下均与原文一致。

[Paper](https://doi.org/10.1109/tsg.2020.2998041) · [Results and limitations](2020_two_source_cpl_large_signal/README.md) · [Editable circuit and results](2020_two_source_cpl_large_signal/native-projects.zip)

## 2021 adaptive droop pv capacity

How do four inverters share the load as PV capacity changes? We corrected our Fig. 7 model by removing an extra N3–N4 feeder and repairing three line impedances. We also restored the 8% row omitted from an earlier data file. Three-phase port currents and controller voltage drops recover the Eq. (23) virtual resistance. Of 14 Table I comparisons, 12 meet the archived ±0.00055 pu tolerance. At 100% the table gives 0.0254 versus 0.0245 applied. At 8% it gives 0.4376 versus 0.4385. Both fit residuals remain visible.

四台逆变器在光伏容量变化时如何分担负载？我们按图 7 更正了自己的馈线模型，去掉多接的 N3–N4 支路，修正三条线路的阻抗，并补回旧数据文件漏掉的 8% 容量点。用三相端口电流与控制器压降反算式 (23) 的虚拟电阻。按归档容差 ±0.00055 pu，表 I 的 14 项中有 12 项符合。容量 100% 时原值 0.0254，复算 0.0245。容量 8% 时原值 0.4376，复算 0.4385。两项均保留为拟合残差。

[Paper](https://doi.org/10.1109/tie.2020.3022524) · [Results and limitations](2021_adaptive_droop_pv_capacity/README.md) · [Editable circuit and results](2021_adaptive_droop_pv_capacity/native-projects.zip)

## 2021 converter admittance nyquist

An averaged three-phase bridge, DC-link capacitor, filter and weak grid close the voltage loops, dq current PIs and PLL. The 0.5% DC voltage reference step at 1 s excites a growing 5.230 Hz mode within the registered 5.0 ± 0.3 Hz tolerance. The Xg=0.5 pu control case decays after the same reference step.

原三相平均桥、直流电容、滤波支路和弱网闭合两个电压外环、电流 PI 和 PLL。1 s 提高直流电压给定 0.5%，实测弱网振荡 5.230 Hz，落在原登记的 5.0 ± 0.3 Hz 内，包络增长。Xg=0.5 pu 对照工况在同一指令阶跃后衰减。

[Paper](https://doi.org/10.1109/tpwrs.2020.2996014) · [Results and limitations](2021_converter_admittance_nyquist/README.md) · [Editable circuit and results](2021_converter_admittance_nyquist/native-projects.zip)

## 2021 dc microgrid droop stability

Two exact witnesses test the choices of H in Eqs. (18)–(23). At 65 kW, state-dependent H gives an initial derivative of +8.808×10⁸ while Eq. (19) gives −1.690×10⁸. With H fixed at the 190 V equilibrium, starting at 182 V and 375 A gives +5.079×10⁷. Both initial voltages are inside the specified band. Independent rational calculations and native terminal readings confirm both signs.

对式 (18)–(23) 的两种 H 取法分别构造了精确反例。65 kW 下，若 H 随电压更新，实际初始导数为 +8.808×10⁸，式 (19) 给出 −1.690×10⁸。若将 H 固定在 190 V 平衡点，从 182 V、375 A 出发，导数仍为 +5.079×10⁷。两处工作电压均在原运行带内。两套有理数计算及工作台电压、电流的独立读数一致。

[Paper](https://doi.org/10.1109/tpel.2020.3019311) · [Results and limitations](2021_dc_microgrid_droop_stability/README.md) · [Editable circuit and results](2021_dc_microgrid_droop_stability/native-projects.zip)

## 2021 dc power voltage derivative droop

Two complete Table II real modes matched on both grids: S7 = −30.0000 and S8 = −645.4222 per second, compared with −30 and −645, each ±0.5. All sixteen real and imaginary components are retained in the receipt. The printed slow-mode pair was not recovered. The four-source Fig. 8 power network operates at its calculated pre-event 400 V PCC with 42 kW of load; this project verifies initialization only.

表 II 的两个完整实根在两个步长下均通过：S7 为 −30.0000、S8 为 −645.4222 每秒，原值为 −30、−645，原容差均为 ±0.5。回执保留八个模态的全部十六个分量。原表的慢模态对未重得。四机功率电路在论文初始三处共 42 kW 负荷下建立了 400 V PCC 工作点，四机只计入初始化核验。

[Paper](https://doi.org/10.1109/TSG.2021.3060074) · [Results and limitations](2021_dc_power_voltage_derivative_droop/README.md) · [Editable circuit and results](2021_dc_power_voltage_derivative_droop/native-projects.zip)

## 2021 dmm llc resonant converter

The editable Table I set 2 circuit includes the full bridge, LLC tank, 33:1 transformer and four rectifier diodes. At the original 25 ns step and the 312.5 and 500 kHz rated-load points, the mapped and separately solved backward-Euler traces agree within 0.000001% current NRMSE and 2 nV mean output error. Four registered software comparisons pass.

采用表 I 第 2 组参数，在工作台中重建全桥、LLC 谐振槽、33∶1 变压器与四二极管整流。用 25 ns 原步长跑 312.5 kHz 和 500 kHz 额定负载。直接映射与独立后向欧拉的谐振电流 NRMSE 均低于 0.000001%，输出平均值差小于 2 nV，通过 4 项原登记软件对照。

[Paper](https://doi.org/10.1109/TIE.2020.2998746) · [Results and limitations](2021_dmm_llc_resonant_converter/README.md) · [Editable circuit and results](2021_dmm_llc_resonant_converter/native-projects.zip)

## 2021 dq admittance event era

An averaged three-phase bridge, DC-link capacitor, filter and weak grid close the voltage loops, dq current PIs and PLL. The 0.5% DC voltage reference step at 1 s excites a growing 5.230 Hz mode within the registered 5.0 ± 0.35 Hz tolerance. The original test grid also receives separate 0.001 pu d/q voltage steps. Four measured current responses at 2.5 kHz drive a tenth-order ERA fit.

原三相平均桥、直流电容、滤波支路和弱网闭合两个电压外环、电流 PI 和 PLL。1 s 提高直流电压给定 0.5%，实测弱网振荡 5.230 Hz，落在原登记的 5.0 ± 0.35 Hz 内，包络增长。另在原测试网分别对 d/q 轴施加 0.001 pu 电压阶跃，以 2.5 kHz 四通道电流重跑十阶 ERA。

[Paper](https://doi.org/10.1109/tpwrs.2020.3040360) · [Results and limitations](2021_dq_admittance_event_era/README.md) · [Editable circuit and results](2021_dq_admittance_event_era/native-projects.zip)

## 2021 four converter gfm placement

Six pairs of converters switch to grid-forming control in a ten-bus circuit. Measured branch voltages and currents give the reactances. All six generalized short-circuit ratios in Table I differ by less than 0.000048 at both 12.5 and 6.25 µs, within the archived ±0.00006. Buses 3 and 4 rank first at 5.771114 against 5.7711. Buses 1 and 2 give 3.150388.

在十节点电路中分别将六对变流器切换为构网控制，按实测支路电压、电流反求电抗。表 I 的六项广义短路比在 12.5 和 6.25 µs 步长下最大绝对偏差均小于 0.000048，归档容差为 ±0.00006。节点 3 和 4 最优，原值 5.7711，复算 5.771114。节点 1 和 2 为 3.150388。

[Paper](https://doi.org/10.1109/tpwrs.2020.3042741) · [Results and limitations](2021_four_converter_gfm_placement/README.md) · [Editable circuit and results](2021_four_converter_gfm_placement/native-projects.zip)

## 2021 ipmsm mtpv flux weakening

Using a 48 V three-phase averaged bridge, the Table III machine and measured-current feedback, two integration steps estimate the conventional current-circle cutoff as 4.1573 and 4.1577 pu. Fig. 8 gives 4.2 ± 0.1 pu. The study also records high-speed MTPV torque and the positive-current-magnitude check for the separate SPMSM branch.

在 48 V 三相平均桥、表 III 电机和实测电流闭环上，核对图 8 常规电流圆的零转矩速度界限。原文为 4.2 ± 0.1 pu；两种积分步长由实测电压反算 4.1573 和 4.1577 pu。另记录 MTPV 高速转矩和表贴式电机电流幅值检查。

[Paper](https://doi.org/10.1109/TIE.2020.3020029) · [Results and limitations](2021_ipmsm_mtpv_flux_weakening/README.md) · [Editable circuit and results](2021_ipmsm_mtpv_flux_weakening/native-projects.zip)

## 2021 isochronous two inverter voltage droop

Single-phase average H bridges, physical LC filters, line resistors and contactors close the Eq. (4) common-clock power droop with measured virtual resistance. On the Fig. 7–8 connection and load-change schedule, post-step active sharing ratios are 1.017930 and 1.027185, and reactive sharing ratios in both windows are near unity. Three of the four previously registered ratio targets meet ±0.03.

单相平均 H 桥、物理 LC 滤波、线路与接触器接入式 (4) 同步时钟有功下垂和实测虚拟电阻闭环。按图 7–8 的三机接入和负荷时刻，阶跃后有功比为 1.017930、1.027185，两窗无功比均约 1，原登记四项比值中的三项满足 ±0.03。

[Paper](https://doi.org/10.1109/TSG.2020.3037159) · [Results and limitations](2021_isochronous_two_inverter_voltage_droop/README.md) · [Editable circuit and results](2021_isochronous_two_inverter_voltage_droop/native-projects.zip)

## 2021 ladrc pll admittance weak grid

The physical DC link, three bridge legs, damped LC filters, network and both PLLs reproduce all eight Table II cases on both integration grids. PI-PLL becomes unstable at SCR 1.2; LADRC-PLL still decays. Both 2×2 admittances are measured at 34 frequencies. Following a 5° phase drop at SCR 2, the rail enters a ±2 V band after 29.7 ms with LADRC and 214.2 ms with PI.

真实直流电容、三相桥、阻尼 LC、电网及两套锁相控制在 SCR=3、2、1.5、1.2 复跑。两步长均通过表 II 八项，PI-PLL 在 SCR=1.2 增长，LADRC-PLL 仍衰减。34 个频率点重测 2×2 导纳。SCR=2 相位跌落 5° 后，母线进入 ±2 V 带分别用时 29.7 ms、214.2 ms。

[Paper](https://doi.org/10.1109/tie.2020.3044789) · [Results and limitations](2021_ladrc_pll_admittance_weak_grid/README.md) · [Editable circuit and results](2021_ladrc_pll_admittance_weak_grid/native-projects.zip)

## 2021 llc parallel hidden mode

The criterion following Eq. (20) predicts circulating-current instability from the zeros of the two individual port-plus-cable impedances. At κv=2 each impedance has two right-half-plane zeros. Kirchhoff’s current law gives a different denominator for the interconnected current response. Its degree-23 polynomial and both standalone reference denominators have zero right-half-plane roots. Exact outward rational intervals certify all five Routh counts. The result concerns unequal ports in the printed small-signal model.

式 (20) 后的判据用两台变换器各自端口与电缆串联阻抗的零点判定环流稳定性。取 κv=2，两支阻抗各有两个右半平面零点。由公共节点电流平衡消元，互联环流响应的 23 阶分母没有右半平面根，两台单机参考传递分母也均稳定。有理区间向外取整，五个 Routh 判定的符号均已严格核验。反例适用于印刷小信号模型中的不等支路。

[Paper](https://doi.org/10.1109/TPEL.2020.3040621) · [Results and limitations](2021_llc_parallel_hidden_mode/README.md) · [Editable circuit and results](2021_llc_parallel_hidden_mode/native-projects.zip)

## 2021 modular nine phase pmsm

Fig. 13 torque reversal of the nine-phase PMSM at 1,500 rpm and 450 V. Nine switched legs feed three star windings at 15° displacement with common magnetizing branches. The modular dq current regulators and voltage decoupler close the PWM loop. At 5 kHz switching, 10 kHz double-edge sampling and 6 µs dead time, final-cycle torque was 12.458 N·m (12.457 at half step), within 12.50 ± 0.15 N·m.

图 13 的 1500 rpm、450 V 九相电机转矩反向。三个星接绕组与九个开关桥臂按 15° 布置、共用励磁支路，母线电压经原模块化电流反馈和电压解耦生成 PWM。5 kHz 开关、10 kHz 双边采样、6 µs 死区下，末个电周期平均转矩 12.458 N·m，半步长 12.457 N·m，均在登记的 12.50 ± 0.15 N·m 内。

[Paper](https://doi.org/10.1109/tie.2020.3026271) · [Results and limitations](2021_modular_nine_phase_pmsm/README.md) · [Editable circuit and results](2021_modular_nine_phase_pmsm/native-projects.zip)

## 2021 multirate phil feeder voltvar

The five-bus three-phase feeder follows Fig. 10 and Tables II–III. Measured inverter currents are scaled back into the EMT network. At the 0.8 pu operating point the continuous return gives 1.325 Ω port reactance, consistent with an independent line test. A 0.5 s voltage hold gives alternating reactive power, while 50 µs exchange settles. Table IV prints 7681 and 7614 V at bus 4B. Their 67 V difference gives 0.8723% of the full-model voltage, outside the printed 0.055 ± 0.02%.

按图 10 与表 II–III 搭建五节点三相馈线，将数值逆变器实测电流按比例注回。连续电流反馈在 0.8 pu 工作点给出的端口电抗为 1.325 Ω，独立线路验证一致。0.5 s 电压保持会产生交替无功响应，50 µs 更新后收敛。表 IV 的 4 号节点 B 相两栏为 7681 和 7614 V，相差 67 V，按完整模型电压计算为 0.8723%，与刊表 0.055 ± 0.02% 不符。

[Paper](https://doi.org/10.1109/tie.2020.3029465) · [Results and limitations](2021_multirate_phil_feeder_voltvar/README.md) · [Editable circuit and results](2021_multirate_phil_feeder_voltvar/native-projects.zip)

## 2021 phil clock quantization and stability

A feedback amplifier and resistive load reproduce all three Fig. 5 stability classifications. Fig. 6 switches delay at 2 and 2.1 s. Two clock domains are also exercised at 200 initial phases per case. The measured returns match 54 of 57 tabulated theoretical timing fields exactly on both integration grids, yielding 57/60 registered comparisons overall.

在工作台搭建带反馈的功放和电阻负载，图 5 的三种稳定性分类均通过。图 6 在 2 s、2.1 s 两次改变延迟。另将 DRTS 和功率接口的时钟接入回路，逐工况改变 200 次相位，在两种积分步长下，表 I、II 的 57 项理论延迟和变化步数中有 54 项精确相等，合计通过 57/60 项。

[Paper](https://doi.org/10.1109/tie.2020.2972454) · [Results and limitations](2021_phil_clock_quantization_and_stability/README.md) · [Editable circuit and results](2021_phil_clock_quantization_and_stability/native-projects.zip)

## 2021 phil optimal interface

The editable Table IV circuit reproduces the amplifier inductance, series resistance and HUT capacitor. Ring-down gives 20,069.53 rad/s against the 20,100 rad/s resonance described in the Fig. 5 discussion and the registered ±2% tolerance. Separate circuits measure CVI voltage and current feedback from 60 to 900 Hz and test two NVC wiring interpretations.

用工作台重建表 IV 的放大器电感、串联电阻和 HUT 电容。原文图 5 讨论给出共振约 20,100 rad/s，工作台从振铃得到 20,069.53 rad/s，符合原登记 ±2%。另在可编辑回路中复跑 CVI 的 60–900 Hz 电压和电流反馈响应，并比较 NVC 的两种接线解释。

[Paper](https://doi.org/10.1109/TIE.2020.3032918) · [Results and limitations](2021_phil_optimal_interface/README.md) · [Editable circuit and results](2021_phil_optimal_interface/native-projects.zip)

## 2021 pv weak grid reduced dc models

Static transfer limit in Table II. Set reactive power to zero at the PCC using the converter current before the shunt capacitor in Fig. 1. At 0.935 pu active power and an assumed 1 pu grid source, six circuit measurements give critical reactances of 0.74472 and 0.74471 pu at 10 and 5 µs. Both meet the reproduction tolerance of ±0.005 pu around the reported 0.74 pu. Independent load flow gives 0.74468 pu.

表 II 的静态输电极限。按图 1，在并联电容前以变流器支路电流计算并网点无功，令其为零。取有功 0.935 pu，电网等效电压假设为 1 pu。由六组电路实测功率估算临界电抗，10 与 5 µs 步长分别得到 0.74472、0.74471 pu，落在原文 0.74 pu 的复现容差 ±0.005 pu 内。独立潮流解为 0.74468 pu。

[Paper](https://doi.org/10.1109/tste.2021.3061296) · [Results and limitations](2021_pv_weak_grid_reduced_dc_models/README.md) · [Editable circuit and results](2021_pv_weak_grid_reduced_dc_models/native-projects.zip)

## 2021 sg ibg mapa

The grid drops from 1 to 0.1 pu. Measured generator currents and converter voltage close the swing and algebraic PLL loops in the positive-sequence circuit of Fig. 1(b). Figure 2 reports critical clearing times of 264, 328 and 241 ms for A, B and C. Both grids bracket the limits at 264.2–264.3, 328.2–328.3 and 241.1–241.2 ms. Both ends of each interval meet the archived ±1.2 ms tolerance. An unstable equilibrium limits A. The maximum angle permitted by the PLL limits B and C.

电网电压从 1 降至 0.1 pu。用图 1(b) 的正序电路测量同步机电流与变换器端压，闭合转子摆动和代数锁相环。图 2 的 A、B、C 临界切除时间为 264、328、241 ms。两个步长都将边界夹在 264.2–264.3、328.2–328.3、241.1–241.2 ms，各区间两端均落在归档容差 ±1.2 ms 内。A 受不稳定平衡点限制，B、C 受锁相环最大允许功角限制。

[Paper](https://doi.org/10.1109/tpwrs.2020.3033468) · [Results and limitations](2021_sg_ibg_mapa/README.md) · [Editable circuit and results](2021_sg_ibg_mapa/native-projects.zip)

## 2021 two bus line droop stability

The three-phase R–L line and measured-power droop circuits replay Appendix B. Native current decay gives 31.831 ms against the original 30 ms approximation and registered ±3 ms. Additional runs check the 0.5–2 Hz power coefficient and stability with the 5 Hz filter.

附录 B 的三相 R–L 线路与实测功率下垂闭环已复跑。原文线路时标约 30 ms，原容差 ±3 ms，工作台自由衰减测到 31.831 ms。另核对 0.5–2 Hz 的低频功率系数和 5 Hz 滤波下的稳定性。

[Paper](https://doi.org/10.1109/TPWRS.2021.3061434) · [Results and limitations](2021_two_bus_line_droop_stability/README.md) · [Editable circuit and results](2021_two_bus_line_droop_stability/native-projects.zip)

## 2021 vsg transient damping

First swing in Fig. 3(a). With 48 mΩ, 12 mH and 314 rad/s from Table I, phase voltage drops from 100 to 60 V peak. Measured voltage and current feed active power, reactive droop and high-pass damping back to the averaged bridge. For five gains over 0.56–1.65 rad, the worst angular speed RMSE against the source curves is 0.00756 rad/s. Both 2 and 1 µs steps meet the original 0.020 rad/s limit.

图 3(a) 的首摆。表 I 的 48 mΩ、12 mH 和 314 rad/s 下，电网相电压峰值由 100 V 降至 60 V。三相平均桥反馈实测电压和电流，虚拟同步机按有功、无功及高通阻尼调节桥臂。五档增益在功角 0.56–1.65 rad 内对原图的最大转速偏差均方根误差为 0.00756 rad/s，2 与 1 µs 步长均满足原门槛 0.020 rad/s。

[Paper](https://doi.org/10.1109/tpel.2021.3074027) · [Results and limitations](2021_vsg_transient_damping/README.md) · [Editable circuit and results](2021_vsg_transient_damping/native-projects.zip)

## 2022 dc cpl certified roa

The 300 W one-bus command is 64.774 V against 64.8±0.15 V. Both native integration grids locate the 49-state recovery boundary within 59.383–59.461 V against 59.4±0.35 V. All 15 reconstructed designs in Tables II–VI have strict box certificates; 9 published rounded commands pass the same certificates. In the 14-bus grid all four projected corners return to equilibrium. Rational checks cover the whole 34-dimensional box at the printed dispatch, and several independent sector choices yield feasible dispatches.

300 W 单母线的设计电压为 64.774 V，原文 64.8±0.15 V。两种积分步长在 49 个初态上的恢复边界落在 59.383–59.461 V，均通过原 59.4±0.35 V。表 II–VI 的 15 个独立设计均给出覆盖整个扰动框的严格证书，其中 9 个原文舍入电压也通过同一证书。14 母线按原文设定值求解，图 5 的四个投影角点均返回平衡。有理数校验覆盖 34 维扰动框全部初态，并独立重算了不同扇区下的调度。

[Paper](https://doi.org/10.1109/tpwrs.2022.3167315) · [Results and limitations](2022_dc_cpl_certified_roa/README.md) · [Editable circuit and results](2022_dc_cpl_certified_roa/native-projects.zip)

## 2022 dual sequence pll equilibria

Measured voltage and current close two sequence PLLs and the proportional-resonant regulator of a three-phase averaged bridge. Three runs identify each faulted network and a fourth checks it. Applying Eqs. (17)–(19) gives all 12 equilibrium limits in Table IV within the archived ±0.01 pu band at 20 and 10 µs. For the largest difference, a line-to-line fault at a positive-sequence angle of +90°, the fine grid gives 0.728972 pu against 0.72 pu.

三相平均桥用端电压和电流闭合双序锁相环与比例谐振电流环。每种故障用三组实跑数据辨识正负序端口，第四组检验。把端口代入式 (17)–(19)，表 IV 的 12 个理论电流边界在 20 和 10 µs 步长下均符合归档容差 ±0.01 pu。最大偏差约 0.008972 pu，来自两相短路、正序电流角 +90°，表值 0.72 pu，细步长复算 0.728972 pu。

[Paper](https://doi.org/10.1109/tpwrs.2021.3098393) · [Results and limitations](2022_dual_sequence_pll_equilibria/README.md) · [Editable circuit and results](2022_dual_sequence_pll_equilibria/native-projects.zip)

## 2022 four inverter stability region

Three-phase RL lines of 6, 100 and 3 km connect four droop-controlled inverters. Terminal-current measurements and voltage perturbations yield 0.00977, 0.33841 and 0.67183 for the three nonzero modes in Fig. 2, compared with 0.01, 0.34 and 0.67. At R/X = 1.3 and k = 0.3, Fig. 3 gives a critical value of 0.826. Growth rates at 5 and 2.5 µs steps give 0.82642 and 0.82606. Both grids meet the archived ±0.008 mode and ±0.001 threshold limits.

在四台下垂控制逆变器之间接入 6、100、3 km 三相 RL 线路。由实测节点电流和电压扰动辨识图 2 的三个非零模态，得到 0.00977、0.33841、0.67183，原图为 0.01、0.34、0.67。图 3 在 R/X = 1.3、k = 0.3 时给出临界值 0.826。按 5 和 2.5 µs 电气步长从振荡增长率反推，分别为 0.82642 和 0.82606。两步长均符合模态 ±0.008、临界值 ±0.001 的归档容差。

[Paper](https://doi.org/10.1109/tpwrs.2021.3121629) · [Results and limitations](2022_four_inverter_stability_region/README.md) · [Editable circuit and results](2022_four_inverter_stability_region/native-projects.zip)

## 2022 gfm gfl duality

At zero grid current, the grid-forming inverter in Figs. 8(a), 9(a) and 10(a) varies line reactance, droop gain and voltage-loop bandwidth separately. Measured currents and capacitor voltages close the three loops around an averaged three-phase bridge. Three sweeps share the starting point, giving 21 dominant pole markers at 19 settings. At 4 and 2 µs, real and imaginary coordinate errors stay below 0.0341 and 0.3005 Hz, within the archived limits of 0.10 and 0.35 Hz.

图 8(a)、9(a)、10(a) 的构网逆变器在零网侧电流下，分别改变线路电抗、下垂增益和电压环带宽。三相平均桥用实测电流和电容电压闭合电流环、电压环与下垂环。三组扫描共用起点，19 个不同工况对应作者图中 21 个主导极点标记。4 和 2 µs 两种步长下，实部与虚部的最大偏差约为 0.03404 和 0.30049 Hz，均低于原协议的 0.10 和 0.35 Hz。

[Paper](https://doi.org/10.1109/tpwrs.2022.3151851) · [Results and limitations](2022_gfm_gfl_duality/README.md) · [Editable circuit and results](2022_gfm_gfl_duality/native-projects.zip)

## 2022 godvs positive sequence dynamic voltage support

The 250 kW PV inverter selects S1, S2 and S3 in the three sags. Positive-sequence voltages extracted from the three terminal phases are 0.55010, 0.51572 and 0.15582 pu at 12.5 µs and 0.55015, 0.51575 and 0.15584 pu at 6.25 µs. All meet the archived ±0.002 pu tolerance against 0.55, 0.5157 and 0.1557 pu in Section V.

250 kW 光伏逆变器在三种跌落下分别进入 S1、S2、S3。工作台从三相端电压提取正序分量。12.5 µs 步长读数为 0.55010、0.51572、0.15582 pu，6.25 µs 为 0.55015、0.51575、0.15584 pu。第 V 节理论值分别为 0.55、0.5157、0.1557 pu，均在归档容差 ±0.002 pu 内。

[Paper](https://doi.org/10.1109/tpwrs.2021.3133715) · [Results and limitations](2022_godvs_positive_sequence_dynamic_voltage_support/README.md) · [Editable circuit and results](2022_godvs_positive_sequence_dynamic_voltage_support/native-projects.zip)

## 2022 nrel wind hydro local frequency reserves

In the 8 m/s linear model with coefficients evaluated at a speed ratio of 0.8, measured three-phase output first rises and then falls. The Fig. 6 feedback loop gives a right-half-plane zero at +0.047946 and a stable pole at −0.047934 rad/s for k = 0.72. At k = 1.08 the pole moves to −0.095866 rad/s. The zero and two pole magnitudes meet the archived ±0.001 rad/s tolerance around 0.048, 0.048 and 0.096 in Table III on both grids.

在 8 m/s、转速系数取 0.8 的线性模型中，实测三相并网功率先升后降。图 6 反馈增益 k = 0.72 时测得右半平面零点 +0.047946、稳定极点 −0.047934 rad/s。k = 1.08 时极点为 −0.095866 rad/s。表 III 的零点及两个极点绝对值为 0.048、0.048、0.096 rad/s，两步长均满足归档容差 ±0.001 rad/s。

[Paper](https://doi.org/10.1109/tpwrs.2021.3104905) · [Results and limitations](2022_nrel_wind_hydro_local_frequency_reserves/README.md) · [Editable circuit and results](2022_nrel_wind_hydro_local_frequency_reserves/native-projects.zip)

## 2022 optimal inverter voltage unbalance attenuation

An averaged three-phase bridge injects current through physical filter and grid inductors. Following the 2 s sag, the controller measures the negative sequence at the PCC and closes the current loop. Case B gives 0.14988 pu with a 500 Hz loop and 0.14978 pu at half time step against the original 0.150 ± 0.006 pu. The 250 and 1,000 Hz cases also meet that tolerance.

三相平均桥通过滤波电感与两条可切换的电网支路相连。2 s 跌落后，控制器从 PCC 电压测出负序并闭环调节电流。Case B 在 500 Hz 电流环下得到 0.14988 pu，半步长为 0.14978 pu，原图为 0.150 ± 0.006 pu。250 和 1000 Hz 两档也在原容差内。

[Paper](https://doi.org/10.1109/tste.2022.3163074) · [Results and limitations](2022_optimal_inverter_voltage_unbalance_attenuation/README.md) · [Editable circuit and results](2022_optimal_inverter_voltage_unbalance_attenuation/native-projects.zip)

## 2022 pll lyapunov roa

With grid voltage at 0.20 pu, the PLL recovers after faults lasting 80, 110 and 130 ms. It slips at 140 ms, matching Table I. The averaged three-phase bridge closes the current loop around measured currents and drives the PLL from terminal voltage. The four Lyapunov values are 0.3017, 0.5495, 0.7291 and 0.8144 versus 0.2974, 0.5496, 0.7318 and 0.8199 in the paper. The largest absolute error is below 0.0056 at both steps, inside the archived ±0.01 tolerance.

电网电压跌至 0.20 pu 后，分别在 80、110、130 和 140 ms 切除故障。三相平均桥用并网点电压驱动锁相环，实测电流反馈到桥臂。前 3 组恢复同步，140 ms 发生滑极，与表 I 一致。表中四个能量值为 0.2974、0.5496、0.7318、0.8199，工作台得到 0.3017、0.5495、0.7291、0.8144。两个步长的最大绝对偏差均小于 0.0056，符合归档容差 ±0.01。

[Paper](https://doi.org/10.1109/tpwrs.2021.3089025) · [Results and limitations](2022_pll_lyapunov_roa/README.md) · [Editable circuit and results](2022_pll_lyapunov_roa/native-projects.zip)

## 2022 spmsm eso inductance adaptation

Can the drive estimate winding inductance at 400, 1000 and 1500 rpm? Three-phase current feedback drives an extended state observer and predictive current controller. We corrected our prediction order and aligned the modulation angle with the electrical sampling grid. Fig. 6 gives about 175 H⁻¹, with an archived tolerance of ±2 H⁻¹. Steady window means across both grids and all three speeds span 175.35–175.42 H⁻¹. They count as one comparison. Startup peaks depend on our assumed initial state and enable time.

表贴式永磁同步电机在 400、1000、1500 rpm 下，能否估出绕组电感？我们用三相逆变器的电流反馈驱动扩张状态观测器和预测电流控制器，更正了旧程序中预测量的更新顺序，并按电气步长对齐调制角。图 6 的逆电感参考值约 175 H⁻¹，归档容差 ±2 H⁻¹。两个步长、三个转速下的稳态窗口均值为 175.35–175.42 H⁻¹，计作一项。图中启动尖峰来自独立设置的初值和自适应投入时刻。

[Paper](https://doi.org/10.1109/tie.2021.3095816) · [Results and limitations](2022_spmsm_eso_inductance_adaptation/README.md) · [Editable circuit and results](2022_spmsm_eso_inductance_adaptation/native-projects.zip)

## 2022 teg ftsmc boost mppt

For the allowable choice p=5, q=3 and any finite positive β, the printed spatial-derivative surface in Eq. (26) is nonzero at the maximum of the paper’s own linear TEG power curve. A rational certificate proves this without numerical integration. At 80 °C and β=8, ideal regulation of the printed surface gives 0.94481 A and 11.05242 W, while the source maximum is 1.55556 A and 13.06667 W. Two independent operating-point circuits and a continuous power sweep corroborate the separation.

在允许的 p=5、q=3 和任意有限正 β 下，式 (26) 印刷的电流导数滑模面在论文自身线性热电源的最大功率点取非零值。有理数证书直接证明这一点。在 80 °C、独立选取 β=8 时，理想调节至该滑模面给出 0.94481 A、11.05242 W，真最大功率点为 1.55556 A、13.06667 W。两个独立工作点和连续功率扫描对这一分离给出电路验证。

[Paper](https://doi.org/10.1109/TIE.2022.3152007) · [Results and limitations](2022_teg_ftsmc_boost_mppt/README.md) · [Editable circuit and results](2022_teg_ftsmc_boost_mppt/native-projects.zip)

## 2022 topology invariant dc sector

Four registered checks pass in the Fig. 4 analytical example. Native terminal-current oscillations yield a coupled critical gain of 20.77636, a local certificate boundary of 18.08535, a fraction of 0.87048 and a boundary frequency of 7.58705 rad/s. The separate six-buck mesh returns all outputs to their own setpoints after the 0.5 V source step. Its node voltages document the independent line realization and carry no original-trace agreement count.

图 4 两节点算例的四个登记点均通过。由原生端口电流振荡得到联网临界增益 20.77636、局部证书边界 18.08535、两者之比 0.87048，以及局部边界频率 7.58705 rad/s。另建的六路 Buck 网状系统在电源增加 0.5 V 后，各路输出回到自身参考。网状系统使用独立抽取的线路长度，其电压波形未计入与原图一致的数量。

[Paper](https://doi.org/10.1109/TPWRS.2021.3110803) · [Results and limitations](2022_topology_invariant_dc_sector/README.md) · [Editable circuit and results](2022_topology_invariant_dc_sector/native-projects.zip)

## 2022 vsg virtual resistance

The VSG loop couples a three-phase R–L grid and average bridge to measured PCC power. Fig. 10 cases 1 and 4 give first-swing angles of 1.601 and 1.460 rad and peak speed deviations of 1.892 and 1.763 rad/s, all inside the registered source tolerances. In the held 0.40 pu sag of Fig. 15, the 20 W/V case slips after about 1.431 s while the 50 W/V case stays synchronized.

三相 R–L 电网、平均桥与实测 PCC 功率组成 VSG 闭环。图 10 工况 1 和 4 的首摆功角为 1.601、1.460 rad，峰值频偏为 1.892、1.763 rad/s，均在原容差内。图 15 的 0.40 pu 持续跌落中，20 W/V 约 1.431 s 后失步，50 W/V 保持同步。

[Paper](https://doi.org/10.1109/TIE.2021.3082055) · [Results and limitations](2022_vsg_virtual_resistance/README.md) · [Editable circuit and results](2022_vsg_virtual_resistance/native-projects.zip)

## 2023 asymmetric sequence blackbox inverter model

A three-wire bridge implements the paper’s decoupled current control and quarter-cycle sequence detector. The two published blackbox transfer functions independently observe the same port. Digitized Fig. 10 measured current steps are −0.653 A (negative d) and −2.011 A (negative q). The identified channels yield −0.657 and −1.986 A. Both physical current components show a sustained response, meeting the two registered qualitative comparisons.

按论文的解耦电流控制和四分之一周波延迟搭建三线并网桥，并在同一端口运行论文公布的两条黑箱传递函数。图 10 实测负序 d、q 电流阶跃为 −0.653、−2.011 A；两条原文传递函数在工作台给出 −0.657、−1.986 A。独立功率级两条电流均出现持续响应，满足两项登记的定性对照。

[Paper](https://doi.org/10.1109/tpel.2023.3296786) · [Results and limitations](2023_asymmetric_sequence_blackbox_inverter_model/README.md) · [Editable circuit and results](2023_asymmetric_sequence_blackbox_inverter_model/native-projects.zip)

## 2023 dvpp local adaptive participation

Three grid-forming converters share bus 2. Starting at 1 MW wind and 2 MW PV, a 28 MW load increase yields about 6.58 MW of support after 25 s on both grids, versus 6.52 MW in Fig. 10. All three baseline shares meet ±0.04. A separate 30-to-2 MW PV dispatch event gives wind/PV shares of 0.716/0.285 with the rating proxy, both outside the frozen band. Weights independently read from Fig. 10 give 0.661/0.340 in a calibrated sensitivity.

三台构网变流器接入九母线。从风电 1 MW、光伏 2 MW 的工作点增加 28 MW 负荷，25 秒后两种步长均得约 6.58 MW 调频功率，原图为 6.52 MW，三个静态份额通过原 ±0.04。另将光伏设定从 30 降到 2 MW，按铭牌估算的风/光份额为 0.716/0.285，两项均超差。采用独立从图 10 读出的权重可得 0.661/0.340，这组依赖原图校准。

[Paper](https://doi.org/10.1109/tsg.2023.3311481) · [Results and limitations](2023_dvpp_local_adaptive_participation/README.md) · [Editable circuit and results](2023_dvpp_local_adaptive_participation/native-projects.zip)

## 2023 phil adaptive smith online impedance

Measured-current feedback reproduces the Fig. 8 stability comparison at both time steps. With 1 Ω and 1 mH both the uncompensated and matched branches settle. With 0.769 Ω and the caption’s 0.7692 mH, uncompensated oscillations grow and matched compensation settles. A separate study computes the frozen-predictor stability boundary.

按图 8 图注、表 I 及原 R–L 条件搭建测量电流反馈闭环。两种步长均核实：1 Ω/1 mH 的未补偿和匹配补偿均收敛；0.769 Ω/0.7692 mH 的未补偿振荡增长，匹配补偿后收敛。另独立重算冻结补偿的稳定边界。

[Paper](https://doi.org/10.1109/TIE.2022.3224196) · [Results and limitations](2023_phil_adaptive_smith_online_impedance/README.md) · [Editable circuit and results](2023_phil_adaptive_smith_online_impedance/native-projects.zip)

## 2023 series end winding zero sequence mpcc

Four native switch legs feed series-end windings, with measured phase currents closing all four predictive controllers. At 100 rpm and 0.4 N·m, refined scheme II gives phase-A THD of 54.67% and 55.08% against 53.9 ± 2.5 percentage points. Per-method results and all five speed/load cases are retained.

按图 1 建立四桥臂串联端绕组，三相端电流驱动四种预测控制器。100 rpm、0.4 N·m 的方案 II 细化两步长 A 相 THD 为 54.67% 和 55.08%，对照 53.9 ± 2.5 个百分点。各方法单列，五个工况均含相电流与零序电流。

[Paper](https://doi.org/10.1109/tte.2022.3220591) · [Results and limitations](2023_series_end_winding_zero_sequence_mpcc/README.md) · [Editable circuit and results](2023_series_end_winding_zero_sequence_mpcc/native-projects.zip)

## 2023 six phase ccs delay

Six physical bridge legs drive two isolated stars. Four measured current axes close the predictive controller. The Fig. 8 direction of bias reduction survives averaging, explicit switching and both integration grids. At 64/128 intervals per carrier the uncorrected bias is −49.1/−43.8 mA; with integral correction its magnitude is below 0.04 mA. Weight/noise sweeps and the Fig. 9 speed schedule are included.

六桥臂逆变器驱动双星形感应机，实测四轴电流闭合预测控制器。图 8 的稳态偏置改善方向在平均桥和逐管开关模型、两种积分步长均复现。64/128 格开关计算中，未补偿偏置为 −49.1/−43.8 mA，补偿后绝对值均小于 0.04 mA。另附图 7 的加权与噪声扫描及图 9 的转速阶跃。

[Paper](https://doi.org/10.1109/tie.2022.3206703) · [Results and limitations](2023_six_phase_ccs_delay/README.md) · [Editable circuit and results](2023_six_phase_ccs_delay/native-projects.zip)

## 2023 sparse dc secondary current sharing

The Manchester author manuscript’s Theorem 1 permits K₃=2.5. Four 100 Ω PCC loads give 0.48 A at 48 V, below each 1 A rating, and duty 0.48024. The exact Routh count gives two open-right-half-plane roots, +235.895 ± j1390.529 per second. Independent four-buck waveforms grow at 235.53 and 235.27 per second with 2 and 1 µs steps in the unsaturated region.

曼彻斯特大学收录的作者稿中，定理 1 的增益上界允许 K₃=2.5。四个 PCC 各接 100 Ω，额定 1 A、工作电流 0.48 A、占空比 0.48024。在这个允许工况，严格 Routh 计算给出两个开右半平面根 +235.895 ± j1390.529 s⁻¹。工作台四路 Buck 在未限幅的小扰动区间实测增长率 235.53、235.27 s⁻¹，分别对应 2、1 µs 步长。

[Paper](https://doi.org/10.1109/TPEL.2022.3202655) · [Results and limitations](2023_sparse_dc_secondary_current_sharing/README.md) · [Editable circuit and results](2023_sparse_dc_secondary_current_sharing/native-projects.zip)

## 2023 spmsm zero d current if

Fig. 16 applies and releases 5.8 N·m on the shaft of a three-phase motor with an averaged bridge, FCL, CCL and independent back-EMF PLL. At the assumed 540 V bus and 0.003 N·m·s/rad friction, median loaded d-axis current is −0.00349/−0.03144 A at 450/4,500 rpm; half steps give −0.00206/−0.01853 A, within the registered 0 ± 0.05 A.

图 16 的 5.8 N·m 加载/卸载采用带转轴电机、三相平均桥、FCL、CCL 和独立反电势 PLL。假设 540 V 及 0.003 N·m·s/rad 摩擦，450 与 4500 rpm 的加载平台 d 轴电流中位数为 −0.00349 和 −0.03144 A，半步长为 −0.00206 和 −0.01853 A，均在已登记的 0 ± 0.05 A 内。

[Paper](https://doi.org/10.1109/tpel.2023.3246361) · [Results and limitations](2023_spmsm_zero_d_current_if/README.md) · [Editable circuit and results](2023_spmsm_zero_d_current_if/native-projects.zip)

## 2023 three inverter reactive impedance rls

Three single-phase averaged bridges feed a common bus through individual LCL filters and physical RL feeders. RLS estimates based on measured terminal voltages and feeder currents directly set each virtual impedance. Compensation starts at 3 s, the load doubles at 4 s, and secondary communication fails at 5 s. With a 50 µs estimator clock all three resistance and inductance estimates meet their original ±0.02 Ω and ±0.02 mH tolerances on both integration grids.

三台单相平均桥经独立 LCL 和实际 RL 馈线并联。最小二乘辨识用馈线电流、两端实测电压，结果直接进入虚拟阻抗控制。按原文在 3 s 启用补偿、4 s 加倍负荷、5 s 切断二次通信。50 µs 辨识时钟下，三路 R 和 L 在两种积分步长均落在已登记的 ±0.02 Ω、±0.02 mH 内。

[Paper](https://doi.org/10.1109/tie.2022.3167141) · [Results and limitations](2023_three_inverter_reactive_impedance_rls/README.md) · [Editable circuit and results](2023_three_inverter_reactive_impedance_rls/native-projects.zip)

## 2023 virtual inertia dc cpl capacitance

Native equilibria give 715.515 and 357.758 rad/s at 46 kW, and a critical capacitance of 20.63193 mF at 30 kW and 125 rad/s. All three original comparisons passed. Small 20 W pulses gave growing voltage oscillations at 20.60 mF and decaying oscillations at 20.66 mF, bracketing the boundary at both steps.

原生电路复算单源工作点，46 kW 时得到 715.515、357.758 rad/s，30 kW、125 rad/s 时电容临界值为 20.63193 mF，三项均在原容差内。另用 20 W 小脉冲测得 20.60 mF 的电压振荡包络增长、20.66 mF 的包络衰减，两个步长均把临界值夹在其间。

[Paper](https://doi.org/10.1109/TPEL.2023.3243138) · [Results and limitations](2023_virtual_inertia_dc_cpl_capacitance/README.md) · [Editable circuit and results](2023_virtual_inertia_dc_cpl_capacitance/native-projects.zip)

## 2023 vsg energy virtual inductance

Three-phase average bridges and physical filter and grid R–L branches close the VSG at the reported 10 kHz controller clock, with Eq. (23) virtual-inductance power feedback and an incremental-offset comparison. All three Fig. 3 stability classifications at Rg=0.8, 1.2 and 1.6 Ω agree. Fifteen editable circuits meet the independent numerical and solver-refinement checks.

三相平均桥、物理滤波及电网 R–L 支路闭合 VSG，按原 10 kHz 时钟接入式 (23) 虚拟电感功率前馈和增量偏置对照。图 3 的 Rg=0.8、1.2、1.6 Ω 稳定性符号三项均与原文一致。15 个工程通过独立数值及步长检查。

[Paper](https://doi.org/10.1109/TIE.2022.3148749) · [Results and limitations](2023_vsg_energy_virtual_inductance/README.md) · [Editable circuit and results](2023_vsg_energy_virtual_inductance/native-projects.zip)

## 2023 vsm harmonic sequence sink

The editable ReproGrid circuits recreate three-phase average bridges, grid branches and virtual impedance ports. All 10 theoretical peak currents and 5 fifth-harmonic line-voltage values in Tables III and IV meet the registered ±0.1 A and ±0.2 V tolerances on both grids and in both runtimes. Eight additional circuits measure sensitivity to retaining the filter capacitor. Configuration C amplifies the injected fifth-harmonic PCC voltage by 1.40×, consistent with the paper’s prediction.

在 ReproGrid 工作台搭建三相平均桥、线路和虚拟阻抗端口。表 III–IV 的 10 项理论峰值电流和 5 项五次谐波线电压，在两种步长和两个运行环境中均达到预先登记的 ±0.1 A、±0.2 V。另有 8 个算例保留滤波电容，评估该近似的灵敏度。构型 C 的五次谐波并网点电压放大到注入值的 1.40 倍，与原论文的理论预测一致。

[Paper](https://doi.org/10.1109/TIE.2022.3222642) · [Results and limitations](2023_vsm_harmonic_sequence_sink/README.md) · [Editable circuit and results](2023_vsm_harmonic_sequence_sink/native-projects.zip)

## 2024 do gfm

Fig. 9 ramps grid frequency from 50 to 49 Hz over 0.2–0.7 s. Three inductor currents feed the disturbance observer and bridge control in Eqs. (13) and (18). With a lossless 0.15 pu filter, grid power averaged over 1.2–1.3 s is 0.61072 and 0.61056 pu on the two grids. Both meet the retained ±0.025 pu tolerance around the reported approximate 0.60 pu. Independent continuous equilibrium gives 0.61327 pu.

图 9 的电网频率从 0.2 s 到 0.7 s 由 50 降至 49 Hz。三相电感电流反馈至扰动观测器，控制器按式 (13)、(18) 驱动变流桥。按无损模型和 0.15 pu 电感测量 1.2–1.3 s 的电网有功，主步长与半步长分别为 0.61072 和 0.61056 pu，均在原文约 0.60 pu 的复现容差 ±0.025 pu 内。独立连续解为 0.61327 pu。

[Paper](https://doi.org/10.1109/tpel.2024.3433503) · [Results and limitations](2024_do_gfm/README.md) · [Editable circuit and results](2024_do_gfm/native-projects.zip)

## 2024 dual pmsm five leg overmodulation

At the original 64 V and 5 kHz, a selected sector-I command of 20 V at 30° produces 23.0940 V under the manuscript’s Eq. (9). Exact volt-seconds give 20 V and the switched workbench gives 20.0457 V on both grids. Shared-leg states also determine the two disputed Table I entries, and Table III motors run in current feedback.

在原 64 V、5 kHz 的共享桥臂内，取两电机 20 V、30° 的扇区 I 测试指令。作者稿式 (9) 给 23.0940 V；伏秒解给 20 V，开关电路双步长实测约 20.0457 V。另核对 Table I 的 (I, IV) 与 (I, VI) 两项，并用表 III 双电机完成电流闭环。

[Paper](https://doi.org/10.1109/TIE.2023.3245221) · [Results and limitations](2024_dual_pmsm_five_leg_overmodulation/README.md) · [Editable circuit and results](2024_dual_pmsm_five_leg_overmodulation/native-projects.zip)

## 2024 gain phase gfl small system

Example 2 closes the original LCL, average bridge, PQ loops, current loop and PLL. The 0.20 and 0.25 pu finite reactor steps decay. Interpreting the pre-event 1.0135 pu source-plot voltage as the filter voltage puts the small-disturbance boundary near 0.292 and 0.293 pu on the two grids, within the registered 0.295 ± 0.005 pu.

例 2 的三相 LCL、平均桥、P/Q 外环、电流环和 PLL 完成原图 17 的三次电抗切换，0.20、0.25 pu 两档均衰减。将原图事件前 1.0135 pu 读作滤波端电压时，两步长的小扰动临界值约为 0.292、0.293 pu，落入原登记 0.295 ± 0.005 pu。

[Paper](https://doi.org/10.1109/tpwrs.2024.3380528) · [Results and limitations](2024_gain_phase_gfl_small_system/README.md) · [Editable circuit and results](2024_gain_phase_gfl_small_system/native-projects.zip)

## 2024 gfm bess subsynchronous damping

Thirteen positive-sequence injections into the wind converter place the lower impedance crossing at 84.26 Hz against the published 85 ± 2 Hz. At 1.25 MW without the BESS the incremental terminal-power oscillation grows (+0.72 per second). Both observations pass on both grids. At Dd=40, the third original check depends on the unpublished sensor cutoff: +6.89 per second at 100 Hz and -3.47 at 200 Hz.

在风机变流器端口逐频注入正序电压，13 个频点测得低频侧幅值交点为 84.26 Hz，原文为 85 ± 2 Hz。未接储能时，1.25 MW 下的小扰动功率振荡增长率为 +0.72 s⁻¹。两项均在两个步长下通过。第三项 Dd=40 的阻尼方向取决于未公开的测量带宽，100 Hz 时为 +6.89 s⁻¹，200 Hz 时为 -3.47 s⁻¹。

[Paper](https://doi.org/10.1109/tpel.2024.3354409) · [Results and limitations](2024_gfm_bess_subsynchronous_damping/README.md) · [Editable circuit and results](2024_gfm_bess_subsynchronous_damping/native-projects.zip)

## 2024 ipmsm minimum current qp

With two assumed pole pairs and unsaturated Table I inductances, the standstill average bridge gives 8.9932 N·m at the limiting weight, within 9.02 ± 0.08 N·m. An independent projection solver corroborates it. At three times the weight the sampled current peaks at 18.083 A. The six-switch bridge at the limiting weight gives 8.8318 N·m, or 8.8795 N·m at half step, outside tolerance.

在假设两对极、采用表 I 未饱和电感时，静止平均桥在临界权重下得到 8.9932 N·m，满足 9.02 ± 0.08 N·m；独立投影求解复核。三倍权重时采样峰值 18.083 A。六开关桥在临界权重下的 8.8318 N·m、半步长 8.8795 N·m 均超差。

[Paper](https://doi.org/10.1109/tie.2023.3308132) · [Results and limitations](2024_ipmsm_minimum_current_qp/README.md) · [Editable circuit and results](2024_ipmsm_minimum_current_qp/native-projects.zip)

## 2024 phil virtual shifting

At the 90% shift of Table I Set 1, the full R–L characteristic in Eq. (11) has a growing pole pair near 3.785 kHz with real part about +11505/s. Two executable proofs certify a finite pole and a separate high-frequency family. Fig. 4 omits the current derivatives in Eqs. (7)–(8) and can settle on the same workbench. Of 32 Fig. 6 comparisons across the two impedance sets, 22 meet the original tolerances on both grids.

表 I 第一组移阻 90% 时，式 (11) 的完整 R–L 模型在 3.785 kHz 附近有一对增长极点，实部约 +11505/s。两份可执行证明分别核对有限频率根和高频根族。图 4 按式 (7)–(8) 省略电流导数，在同一工作台上可稳定。两组电路对图 6 的 32 项逐项复测，22 项在两种积分步长下均落入原容差。

[Paper](https://doi.org/10.1109/tie.2023.3269467) · [Results and limitations](2024_phil_virtual_shifting/README.md) · [Editable circuit and results](2024_phil_virtual_shifting/native-projects.zip)

## 2024 pmsm prescribed performance barrier motion

The shaft-mounted PMSM runs the disturbance observer and constrained QP under all three load histories. Peak q-axis commands are 4.451, 10.000 and 3.712 A, respecting the published ±10 A reference limit. In Case II measured winding q current reaches 10.161 A (10.148 at half step); the reference limit does not bound instantaneous winding current.

按原三组扰动搭建带转轴和电流反馈的永磁机，运行非线性扰动观测器和约束二次规划。三组 q 轴指令峰值分别 4.451、10.000、3.712 A，均满足原文对参考电流的 ±10 A 限制。Case II 实际绕组电流可达 10.161 A（半步长 10.148 A），不能把参考限幅解释为瞬时绕组限流。

[Paper](https://doi.org/10.1109/tie.2024.3384527) · [Results and limitations](2024_pmsm_prescribed_performance_barrier_motion/README.md) · [Editable circuit and results](2024_pmsm_prescribed_performance_barrier_motion/native-projects.zip)

## 2024 thruster torsional nonideal gi

The speed difference across shaft 2 feeds back to the induction drive in the six-inertia thruster. Inferring stiffness from shaft torque and speed gives undamped modes of 9.41593 and 101.49797 Hz against 9.42 ±0.12 and 101.55 ±0.8 Hz. The upper endpoint of the 50 Hz design in Fig. 13 gives 4.54595 dB against 4.54 ±0.06 dB.

六惯量推进轴系，第二轴的转速差反馈至感应电机转矩指令。按表 I 的转矩与转速关系反算轴刚度，第一、第三阶无阻尼频率分别为 9.41593 和 101.49797 Hz，原值 9.42 ±0.12 和 101.55 ±0.8 Hz。图 13 的 50 Hz 设计上端增益裕度为 4.54 ±0.06 dB，复算 4.54595 dB。

[Paper](https://doi.org/10.1109/tpel.2023.3334486) · [Results and limitations](2024_thruster_torsional_nonideal_gi/README.md) · [Editable circuit and results](2024_thruster_torsional_nonideal_gi/native-projects.zip)

## 2025 dq dvoc steady dynamic tracking

Three-phase average bridges and physical 3 mH filter and 5 mH grid inductors close the classic αβ and dq oscillator loops using measured phase currents. The four Table II reactive-error magnitudes at 0, 50, 100 and 200 µs are 0, 0.085268, 0.185779 and 0.446030 pu, within the previously registered ±0.035 pu tolerance. A separate nonzero-reference dq trial at 200 µs gives P=0.250313 and Q=0.099214 pu.

三相平均桥、3 mH 滤波和 5 mH 电网电感、实测相电流闭合经典 αβ 与 dq 振荡器。表 II 的 0、50、100、200 μs 四项无功误差幅值实测 0、0.085268、0.185779、0.446030 pu，均满足原登记 ±0.035 pu 容差。200 μs 的 dq 非零参考内部对照实测 P=0.250313、Q=0.099214 pu。

[Paper](https://doi.org/10.1109/TPEL.2025.3556325) · [Results and limitations](2025_dq_dvoc_steady_dynamic_tracking/README.md) · [Editable circuit and results](2025_dq_dvoc_steady_dynamic_tracking/native-projects.zip)

## 2025 gfm active damping inertia preserved

A physical three-phase LC filter, cable and two 115-ohm banks implement the Fig. 10 islanded switch. Three active-power controllers also undergo the Fig. 8/9 250 W reference and −0.05 Hz grid events. Four of six registered RoCoF ratios pass on both grids, including both 200 ms comparisons.

用实接三相 LC、电缆和双 115 Ω 负荷完成图 10 投切，并在图 8/9 的 250 W 指令与 −0.05 Hz 电网阶跃下比较传统、HPF、BPF 三种功率控制器。两种步长下，六个原登记惯性比值通过四个；200 ms 的 HPF、BPF 比值均在原容差内。

[Paper](https://doi.org/10.1109/tie.2024.3481992) · [Results and limitations](2025_gfm_active_damping_inertia_preserved/README.md) · [Editable circuit and results](2025_gfm_active_damping_inertia_preserved/native-projects.zip)

## 2026 esc ultraweak transfer limits

Fig. 3 holds PCC voltage at 1 pu with SCR = 2, line R/X = 1 and a 1 pu current cap. Measured voltage and current close two PI loops around an averaged three-phase bridge, a 100 µH choke and the grid. At 25 and 12.5 µs, discharge reaches 0.86118 and 0.86117 pu. Charge reaches −0.50781 and −0.50779 pu. Both pairs meet the archived ±0.01 pu tolerance for 0.86 and −0.51 pu.

图 3 的静态试验固定并网点电压为 1 pu，短路比为 2，线路 R/X 为 1，电流上限为 1 pu。三相平均桥接入 100 µH 电感和电网，电压与电流双环根据实测信号调制。按 25 和 12.5 µs 步长，放电功率为 0.86118 和 0.86117 pu，充电功率为 −0.50781 和 −0.50779 pu。两组都在原图 0.86 和 −0.51 pu 的归档容差 ±0.01 pu 内。

[Paper](https://doi.org/10.1109/tpel.2026.3665555) · [Results and limitations](2026_esc_ultraweak_transfer_limits/README.md) · [Editable circuit and results](2026_esc_ultraweak_transfer_limits/native-projects.zip)

## 2026 ipmsm pwm material loss factors

At 96 V, 3,600 rpm and 53 N·m command, the normalized voltage integrals decrease from m = 0.6 to 0.9 at all four carrier frequencies. At 10 kHz the eddy factor falls from 2.129 to 1.418 and the anomalous factor from 1.480 to 1.208. Half-step runs and a second independent winding model have the same direction.

在 96 V、3600 rpm、53 N·m 指令下，四组载波均验证调制度从 0.6 到 0.9 时两项归一化电压积分下降。10 kHz 下涡流项从 2.129 降到 1.418，附加损耗项从 1.480 降到 1.208。半步长及第二组独立绕组参数同方向。

[Paper](https://doi.org/10.1109/tte.2026.3677090) · [Results and limitations](2026_ipmsm_pwm_material_loss_factors/README.md) · [Editable circuit and results](2026_ipmsm_pwm_material_loss_factors/native-projects.zip)

## 2026 magnetic router hybrid storage power share

Each port adjusts its switching frequency using its own voltage and current. Scope graticules in Figs. 9 and 10 give load increments of about 100.2 and 100.3 W. After the full step the cycle-averaged circuits settle to about 0.074 W of net ultracapacitor power. Separate 12-MOSFET runs initialized at 100 W give 0.335/0.291 W at 152/110 µH with 2048 gate ticks per carrier. Both refined runs also meet 0 ± 1 W.

三个端口仅凭各自测得的电压、电流调节开关频率。按图 9、10 的示波格线独立读得负载增量约 100.2、100.3 W。周期平均模型经历完整阶跃后，储能电容的净功率均约 0.074 W。12 管开关电路另从 100 W 工作点复跑，2048 格载波下，152/110 µH 的残余功率分别为 0.335/0.291 W，步长减半仍通过 0 ± 1 W。

[Paper](https://doi.org/10.1109/tpel.2026.3669191) · [Results and limitations](2026_magnetic_router_hybrid_storage_power_share/README.md) · [Editable circuit and results](2026_magnetic_router_hybrid_storage_power_share/native-projects.zip)

## 2026 passivity relative degree wall

The physical three-phase averaged bridge uses the authors’ published parameters. All four ordinary-passivity classifications and both registered grid-strength stability directions match Fig. 2. The oscillation decays at SCR 3 and grows at SCR 10. The dominant real parts from the independent continuous model are −0.783 and +0.0173 per second. Independent linearizations of the device and grid ports reproduce the selected Fig. 2(c) ordinates to within 0.00184 in signed-log plot units.

用作者公开参数在三相平均桥上重建图 2。四种相对阶数的普通被动性判定和两种电网强度的稳定性方向共六项均符合登记结果。SCR=3 时扰动衰减；SCR=10 时振荡增长，独立连续模型的主导极点实部分别为 −0.783 和 +0.0173 s⁻¹。图 2(c) 从物理端口分别建立设备与电网的二输入二输出小信号模型，所选频点与原曲线的最大纵轴差为 0.00184。

[Paper](https://doi.org/10.1109/tpwrs.2026.3731445) · [Results and limitations](2026_passivity_relative_degree_wall/README.md) · [Editable circuit and results](2026_passivity_relative_degree_wall/native-projects.zip)

## 2026 pmsm ultralow hfo dc offsets

How slowly can the conventional PI hybrid flux observer track a surface PMSM? Page 6 gives about 20 rpm, with an archived tolerance of ±1 rpm. Using Tables IV and V, we apply opposite flux pulses in a three-phase inverter current loop. Angle errors separate at 20.4 rpm and converge at 20.5 rpm. The two grids give 20.493 and 20.480 rpm. An independent six-state linearization gives 20.463 rpm. This counts as one local threshold.

传统 PI 混合磁链观测器在多低的转速下会失去局部稳定性？论文第 6 页给出约 20 rpm，归档容差 ±1 rpm。按表 IV、V 的表贴电机和增益，在三相逆变器电流环中对估计磁链施加正负小扰动。20.4 rpm 时角误差间距扩大，20.5 rpm 时缩小。两个步长识别的边界为 20.493 和 20.480 rpm，独立六状态线性化给出 20.463 rpm。只计一项局部边界。

[Paper](https://doi.org/10.1109/tte.2026.3664801) · [Results and limitations](2026_pmsm_ultralow_hfo_dc_offsets/README.md) · [Editable circuit and results](2026_pmsm_ultralow_hfo_dc_offsets/native-projects.zip)

## hb dc ripple feedforward

An editable half-bridge, filter inductor and resonant current regulator reproduce seven low-frequency voltage checks from Eqs. (3)–(5) within ±0.012 pu on both grids. In the 45 V / 5 kHz no-load circuit, symmetric sampling reduces the 100 Hz term from 1.192 V to 0.055 V, compared with 1.217 V and 0.241 V read from the laboratory figures. The workbench and independent Fourier integration also reproduce the Fig. 7 modulation spectrum.

用工作台搭建了半桥、滤波电感和电流谐振闭环。式 (3)–(5) 的 7 组低频电压对照在两种步长上均通过原定 ±0.012 pu。按表 I 搭建 45 V、5 kHz 空载试验电路后，单次采样时，100 Hz 电压分量由约 1.192 V 降为 0.055 V，原图实验读数约为 1.217 V 和 0.241 V。图 7 的调制频谱也用工作台和独立积分复算。

[Paper](https://doi.org/10.1109/tpel.2020.2996418) · [Results and limitations](hb_dc_ripple_feedforward/README.md) · [Editable circuit and results](hb_dc_ripple_feedforward/native-projects.zip)

## lcl active damping

A three-phase switching bridge connects the LCL filter, dq current PI, capacitor-current feedback and measured DC voltage loop. Five of six Fig. 4 classifications pass on both grids. A 6.6 A DC supply gives 414.996–414.998 V in the six operating points against 415 V in Table I. Signed dq injection at 2.29 kHz measures about 9.8 and 20.5 dBΩ at 5 and 15 Ω damping, versus 9.31 and 20.44 dBΩ read from Fig. 6 at the same frequency.

三相开关桥接入 LCL、dq 电流 PI、电容电流反馈和直流电压外环。六项图 4 稳定性分类在两个步长上通过五项。按表 I 输入 6.6 A 时，六种工况的直流工作点为 414.996–414.998 V，原值 415 V。用正负 dq 扰动测得 2.29 kHz 端口阻抗，阻尼 5 Ω 和 15 Ω 时分别约 9.8 和 20.5 dBΩ，原图 6 同频读数约 9.31 和 20.44 dBΩ。

[Paper](https://doi.org/10.1109/tie.2017.2696494) · [Results and limitations](lcl_active_damping/README.md) · [Editable circuit and results](lcl_active_damping/native-projects.zip)

## pd parallel fourleg

The four-leg prototype circuit and three-phase eighteen-leg simulation use the published electrical scales. Reallocating legs at requested level transitions with 100 µs current acquisition gives a measured switching-count ratio near 0.753, within 0.73 ± 0.20. The 50 ms modulation step changes the terminal from three to five levels. The eighteen-leg model measures current sharing and harmonic spectra.

按原表搭建四桥臂实验电路与三相十八桥臂仿真电路。四桥臂按电平变化分配器件、每 100 µs 读取电流时，实测开关次数比约 0.753，通过原 0.73 ± 0.20；50 ms 改调制度前后分别得到 3 和 5 个电平。十八桥臂复跑包含分流、谐波和电流反馈切换。

[Paper](https://doi.org/10.1109/tie.2017.2767541) · [Results and limitations](pd_parallel_fourleg/README.md) · [Editable circuit and results](pd_parallel_fourleg/native-projects.zip)

## vcc dpc

A three-phase switched converter closes the power loop on measured voltages and currents. The 5 to 10 A active-current step gives 4.9997 and 9.9994 A. Active power is 1,166.7 and 2,333.3 W against the Fig. 3 plateaus of 1,200 and 2,400 W, within ±110 W. Reactive current and power also meet the original limits.

三相两电平变换器用实测电压和电流闭环控制功率。图 3 的有功电流从 5 A 切到 10 A，复跑得到 4.9997 和 9.9994 A。有功平台为 1166.7 和 2333.3 W，对应原图 1200 和 2400 W，在 ±110 W 内。同期无功电流和无功功率也在原容差内。

[Paper](https://doi.org/10.1109/tpel.2018.2883507) · [Results and limitations](vcc_dpc/README.md) · [Editable circuit and results](vcc_dpc/native-projects.zip)

## vsc lcl

The three-phase switched VSI, LCL filter, discrete PR controller and one-sample delay reproduce the Fig. 18 phase-A current step. Fundamental amplitudes are 12.861 and 6.431 A versus 12.86 and 6.43 A in the paper, each within ±0.65 A.

图 18 的三相两电平开关桥、LCL 滤波器、离散 PR 控制及一拍延迟均在工作台求解。电流阶跃前后 A 相基波幅值分别为 12.861 和 6.431 A，原图为 12.86 和 6.43 A，各容差 ±0.65 A。

[Paper](https://doi.org/10.1109/tpel.2020.2990496) · [Results and limitations](vsc_lcl/README.md) · [Editable circuit and results](vsc_lcl/native-projects.zip)
