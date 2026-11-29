# Power circuits and controllers · 功率电路与控制器

Each download contains the editable circuit, controller code, comparison scope, replay receipts and results figure. 每个下载包均含可编辑电路、控制代码、原文对照范围、复跑记录和结果图。

## 2017 four dgu sliding mode voltage

Four three-phase LC-filtered DGUs and four RL lines close the local voltage loops. The DGU2 reference changes at 40 ms and DGU4 load changes at 60 ms. All four sliding-mode windows and both held-out cascaded-PI windows with zero outer integrator preload meet their registered tolerances.

四台 DGU 的三相滤波器和四条实际 RL 线路接入本地电压反馈。按原文在 40 ms 改变 DGU2 的参考电压、60 ms 改变 DGU4 的负荷。SSOSM 的四个读图时间窗及零外环积分初态的串级 PI 两个留出时间窗，均在原容差内。

[Paper](https://doi.org/10.1109/tie.2017.2694346) · [Results and limitations](2017_four_dgu_sliding_mode_voltage/README.md) · [Editable circuit and results](2017_four_dgu_sliding_mode_voltage/native-projects.zip)

## 2018 pmsm fixed period smc

A switched three-phase bridge, shaft-coupled PMSM and predictive sliding-mode torque controller execute the Fig. 5 reversal from +8.1 to −8.1 N·m at 150 ms. Across 3,754 phase-A gate periods the mean is 79.888 µs (79.900 µs at half step), within the registered 80 ± 5 µs target. Mean torque before and after reversal is +8.103 and −8.099 N·m.

在工作台搭建三相开关桥、带转轴的永磁电机和预测滑模转矩控制器，按图 5 在 150 ms 将 +8.1 N·m 切到 −8.1 N·m。A 相门极的 3754 个周期均值为 79.888 µs，半步长为 79.900 µs，均满足已登记的 80 ± 5 µs 目标。切换前后平均转矩分别为 +8.103 和 −8.099 N·m。

[Paper](https://doi.org/10.1109/tie.2017.2745469) · [Results and limitations](2018_pmsm_fixed_period_smc/README.md) · [Editable circuit and results](2018_pmsm_fixed_period_smc/native-projects.zip)

## 2019 nonlinear dc droop load sharing

Two voltage-sensing controlled source ports implement the elliptic droop law with an explicit feeder. The 380 V crossing gives summed output utilization 1.9718 pu, within the published 1.96 ±0.025 pu at both steps. Scope is the Fig. 11 elliptic characteristic.

按图 10 搭建两路感测端电压的受控功率端口与实际馈线电阻。图 11 的椭圆下垂在母线降至 380 V 时得到总利用率 1.9718 pu，两个步长均满足原登记值 1.96 ±0.025 pu。

[Paper](https://doi.org/10.1109/tpel.2019.2893686) · [Results and limitations](2019_nonlinear_dc_droop_load_sharing/README.md) · [Editable circuit and results](2019_nonlinear_dc_droop_load_sharing/native-projects.zip)

## 2020 dc secondary virtual drop

Four PWM buck stages, physical feeder inductances, local voltage/current PI loops, and the Eq. (12) secondary feedback reproduce the four resistive-load plateaux. The switched model gave 42.332, 48.000, 48.000 and 48.000 V. All fall within the original figure readouts of 42, 48, 48 and 48 V ±0.5 V at both solver steps.

四路 1.25 kHz 降压桥、馈线电感、双闭环 PI 与式 (12) 的环形二次反馈共同驱动阻性负荷。开关模型四段母线平台为 42.332、48.000、48.000、48.000 V，两个步长下均满足图 4(b) 的 ±0.5 V 容差。

[Paper](https://doi.org/10.1109/tsg.2019.2956515) · [Results and limitations](2020_dc_secondary_virtual_drop/README.md) · [Editable circuit and results](2020_dc_secondary_virtual_drop/native-projects.zip)

## 2020 two source cpl large signal

Both native source regulators implement the measured-voltage feedback of Eq. (2). For a 20 s load insertion, 800 and 805 W settled at 30.00 and 29.02 V. At 810 and 825 W the bus crossed the 10 V model boundary. All four published stable/collapsing classifications agreed at 1 ms and 0.5 ms.

按图 3 与式 (2) 将两路输出电流接入母线电容和有损电感馈线。20 s 插入恒功率负载后，800、805 W 分别稳定到 30.00、29.02 V；810、825 W 降至模型规定的 10 V 边界。四种稳态分类在 1 ms 与 0.5 ms 步长下均与原文一致。

[Paper](https://doi.org/10.1109/tsg.2020.2998041) · [Results and limitations](2020_two_source_cpl_large_signal/README.md) · [Editable circuit and results](2020_two_source_cpl_large_signal/native-projects.zip)

## 2021 converter admittance nyquist

An averaged three-phase bridge, DC-link capacitor, filter and weak grid close the voltage loops, dq current PIs and PLL. The 0.5% DC voltage reference step at 1 s excites a growing 5.230 Hz mode within the registered 5.0 ± 0.3 Hz tolerance. The Xg=0.5 pu control case decays after the same reference step.

原三相平均桥、直流电容、滤波支路和弱网闭合两个电压外环、电流 PI 和 PLL。1 s 提高直流电压给定 0.5%，实测弱网振荡 5.230 Hz，落在原登记的 5.0 ± 0.3 Hz 内，包络增长。Xg=0.5 pu 对照工况在同一指令阶跃后衰减。

[Paper](https://doi.org/10.1109/tpwrs.2020.2996014) · [Results and limitations](2021_converter_admittance_nyquist/README.md) · [Editable circuit and results](2021_converter_admittance_nyquist/native-projects.zip)

## 2021 dq admittance event era

An averaged three-phase bridge, DC-link capacitor, filter and weak grid close the voltage loops, dq current PIs and PLL. The 0.5% DC voltage reference step at 1 s excites a growing 5.230 Hz mode within the registered 5.0 ± 0.35 Hz tolerance. The original test grid also receives separate 0.001 pu d/q voltage steps. Four measured current responses at 2.5 kHz drive a tenth-order ERA fit.

原三相平均桥、直流电容、滤波支路和弱网闭合两个电压外环、电流 PI 和 PLL。1 s 提高直流电压给定 0.5%，实测弱网振荡 5.230 Hz，落在原登记的 5.0 ± 0.35 Hz 内，包络增长。另在原测试网分别对 d/q 轴施加 0.001 pu 电压阶跃，以 2.5 kHz 四通道电流重跑十阶 ERA。

[Paper](https://doi.org/10.1109/tpwrs.2020.3040360) · [Results and limitations](2021_dq_admittance_event_era/README.md) · [Editable circuit and results](2021_dq_admittance_event_era/native-projects.zip)

## 2021 modular nine phase pmsm

Fig. 13 torque reversal of the nine-phase PMSM at 1,500 rpm and 450 V. Nine switched legs feed three star windings at 15° displacement with common magnetizing branches. The modular dq current regulators and voltage decoupler close the PWM loop. At 5 kHz switching, 10 kHz double-edge sampling and 6 µs dead time, final-cycle torque was 12.458 N·m (12.457 at half step), within 12.50 ± 0.15 N·m.

图 13 的 1500 rpm、450 V 九相电机转矩反向。三个星接绕组与九个开关桥臂按 15° 布置、共用励磁支路，母线电压经原模块化电流反馈和电压解耦生成 PWM。5 kHz 开关、10 kHz 双边采样、6 µs 死区下，末个电周期平均转矩 12.458 N·m，半步长 12.457 N·m，均在登记的 12.50 ± 0.15 N·m 内。

[Paper](https://doi.org/10.1109/tie.2020.3026271) · [Results and limitations](2021_modular_nine_phase_pmsm/README.md) · [Editable circuit and results](2021_modular_nine_phase_pmsm/native-projects.zip)
