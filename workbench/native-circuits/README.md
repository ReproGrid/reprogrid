# ReproGrid native circuit projects

17 papers and 74 editable PHIL projects. All projects were reopened from the distributed archive using the recorded workbench version. The complete sampled traces matched. The paper index and result captions identify the source comparisons, assumptions and remaining gaps.

本批包含原生电路、控制算法、工作点、波形和 17 张结果图。各项目记录模型可验证的范围。使用本机 PHIL 工作台导入工程，或设置环境变量 `REBUILDIEEE_EMT_STUDIO` 后运行 `node replay.cjs --all`。工作台需另行安装。代数检验只依赖 Python 标准库，可运行 `python3 proofs.py` 和 `python3 dc_certificate.py`。

[Download all projects](reprogrid-native-projects.zip) · [DOI index](index.json) · [Replay verification](verification.json) · [Method findings and scope](method-evidence.json)

| Paper | Circuit and control code | Result figure |
|---|---|---|
| [Control Design and Voltage Stability Analysis of a Droop-Controlled Electrical Power System for More Electric Aircraft](https://doi.org/10.1109/tie.2017.2711552) | [Projects and results](cases/2017_aircraft_dc_droop) | [Figure](figures/2017_aircraft_dc_droop.png) |
| [Robust Stability Analysis of DC Microgrids With Constant Power Loads](https://doi.org/10.1109/tpwrs.2017.2697765) | [Projects and results](cases/2017_dc_microgrid_robust_cpl) | [Figure](figures/2017_dc_microgrid_robust_cpl.png) |
| [Performance Improvement of Model-Predictive Current Control of Permanent Magnet Synchronous Motor Drives](https://doi.org/10.1109/tia.2017.2690998) | [Projects and results](cases/2017_two_vector_pmsm_mpcc) | [Figure](figures/2017_two_vector_pmsm_mpcc.png) |
| [Existence and Stability of Equilibrium of DC Microgrid With Constant Power Loads](https://doi.org/10.1109/tpwrs.2018.2849974) | [Projects and results](cases/2018_dc_microgrid_cpl_fold) | [Figure](figures/2018_dc_microgrid_cpl_fold.png) |
| [On the Convergence of Newton's Method in Power Flow Studies for DC Microgrids](https://doi.org/10.1109/tpwrs.2018.2820430) | [Projects and results](cases/2018_dc_newton_convergence) | [Figure](figures/2018_dc_newton_convergence.png) |
| [High-Frequency Voltage-Injection Methods and Observer Design for Initial Position Detection of Permanent Magnet Synchronous Machines](https://doi.org/10.1109/tpel.2017.2773094) | [Projects and results](cases/2018_pmsm_hfi_initial_position) | [Figure](figures/2018_pmsm_hfi_initial_position.png) |
| [Real-Time Local Volt/Var Control Under External Disturbances With High PV Penetration](https://doi.org/10.1109/tsg.2018.2840965) | [Projects and results](cases/2019_four_bus_realtime_adaptive_volt_var) | [Figure](figures/2019_four_bus_realtime_adaptive_volt_var.png) |
| [An Improved Delay-Suppressed Sliding-Mode Observer for Sensorless Vector-Controlled PMSM](https://doi.org/10.1109/tie.2019.2952824) | [Projects and results](cases/2020_pmsm_delay_smo) | [Figure](figures/2020_pmsm_delay_smo.png) |
| [A Zeno-Free Event-Triggered Secondary Control for AC Microgrids](https://doi.org/10.1109/tsg.2019.2945250) | [Projects and results](cases/2020_zeno_free_event_secondary) | [Figure](figures/2020_zeno_free_event_secondary.png) |
| [A Digital Twin Based Estimation Method for Health Indicators of DC–DC Converters](https://doi.org/10.1109/tpel.2020.3009600) | [Projects and results](cases/2021_buck_dt_health) | [Figure](figures/2021_buck_dt_health.png) |
| [Admittance-Based Stability Analysis: Bode Plots, Nyquist Diagrams or Eigenvalue Analysis?](https://doi.org/10.1109/tpwrs.2020.2996014) | [Projects and results](cases/2021_converter_admittance_nyquist) | [Figure](figures/2021_converter_admittance_nyquist.png) |
| [System-Level Large-Signal Stability Analysis of Droop-Controlled DC Microgrids](https://doi.org/10.1109/tpel.2020.3019311) | [Projects and results](cases/2021_dc_microgrid_droop_stability) | [Figure](figures/2021_dc_microgrid_droop_stability.png) |
| [Time-Domain Measurement-Based $DQ$-Frame Admittance Model Identification for Inverter-Based Resources](https://doi.org/10.1109/tpwrs.2020.3040360) | [Projects and results](cases/2021_dq_admittance_event_era) | [Figure](figures/2021_dq_admittance_event_era.png) |
| [Ensuring Transient Stability With Guaranteed Region of Attraction in DC Microgrids](https://doi.org/10.1109/tpwrs.2022.3167315) | [Projects and results](cases/2022_dc_cpl_certified_roa) | [Figure](figures/2022_dc_cpl_certified_roa.png) |
| [Communication-Free Equivalent Grid Impedance Estimation Technique for Multi-Inverter Systems](https://doi.org/10.1109/tie.2022.3159921) | [Projects and results](cases/2023_communication_free_grid_impedance) | [Figure](figures/2023_communication_free_grid_impedance.png) |
| [Model Predictive Current Control With Model-Aid Extended State Observer Compensation for PMSM Drive](https://doi.org/10.1109/tpel.2022.3225626) | [Projects and results](cases/2023_pmsm_maeso_mpcc) | [Figure](figures/2023_pmsm_maeso_mpcc.png) |
| [Quantitative Stability Conditions for Grid-Forming Converters With Complex Droop Control](https://doi.org/10.1109/tpel.2024.3404251) | [Projects and results](cases/2024_complex_droop) | [Figure](figures/2024_complex_droop.png) |
