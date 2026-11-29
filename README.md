# ReproGrid · 论文复现库

面向电力电子与控制的独立复现项目。双语目录覆盖电力系统、电力电子、电机驱动与仿真等研究方向。每篇论文独立记录算法、证据、优点与局限、缺失信息以及 2–3 个视频条目。

[项目网站（中英文）](https://reprogrid.org) · [全部复跑包 / All replay packages](reproductions/README.md)

## 本地浏览早期网站示例

需要 Node.js 20+ 和 Python 3.9+，网站构建与首篇试点无需第三方依赖。其余计算实验使用各自锁定的 Python 3.12 依赖。

```sh
node scripts/build.mjs
python3 -m http.server 8000 --directory dist
```

打开 <http://localhost:8000>，或访问英文入口 <http://localhost:8000/en/>。页面顶部可切换语言。两种语言共用计算结果与下载文件。

## 复跑首篇试点

```sh
python3 papers/rfpsc-linear/run.py --out /tmp/reprogrid-rfpsc
diff -r -x '._*' papers/rfpsc-linear/results /tmp/reprogrid-rfpsc
```

[RFPSC 试点说明](papers/rfpsc-linear/README.md)记录来源、实验范围和结果定义。


## 已验证的计算复现 / Verified computational reproductions

| 方向 / Track | 论文 / Paper | 证据范围 / Scope |
| --- | --- | --- |
| 构网控制 / GFM | [RFPSC](reproductions/2020_rfpsc) | 解析与平均模型 / Analytical and averaged models |
| 构网稳定 / GFM stability | [PSC transient stability](reproductions/2018_psc_transient) | 标量模型与限流边界 / Scalar model and current threshold |
| 构网稳定 / GFM stability | [Robust analytical PSC tuning](reproductions/2019_psc_robust) | 频响、附录公式与高无功边界 / Frequency response, formula checks and high reactive injection |
| 构网控制 / GFM | [DO-GFM](reproductions/2024_do_gfm) | 平均模型、PWM 对照与弱网原图差距 / Averaged model, PWM replay and weak-grid plot gap |
| 实时仿真 / Real-time simulation | [DMM](reproductions/2022_dmm_resonant_boost) | 谐振升压离线验证 / Offline resonant boost replay |
| 构网稳定 / GFM stability | [Complex droop](reproductions/2024_complex_droop) | 算例 I–III 与阻抗角 / Cases I–III and impedance angle |
| 数字孪生 / Digital twin | [Online impedance identification](reproductions/2024_tie_dt_impedance) | 六组三相平均模型 / Six averaged three-phase benchmarks |
| 构网稳定 / GFM stability | [VSG parameter constraints](reproductions/2019_vsg_parameter_constraints) | 传递函数复跑与算例 3 差异 / Transfer-function replay and Case 3 discrepancy |
| 构网稳定 / GFM stability | [VSG transient damping](reproductions/2021_vsg_transient_damping) | 电压跌落与暂态稳定增益区 / Voltage dip and transient gain region |
| 构网稳定 / GFM stability | [GFM current reference saturation](reproductions/2022_gfm_current_saturation) | 18 组全电压跌落工况、第一摆与电流角上界 / 18 full-sag cases, first-swing boundary and current-angle bound |
| 电机控制 / Motor control | [PMSM high-frequency injection](reproductions/2018_pmsm_hfi_initial_position) | 观测器、归一化和 q 轴误锁 / Observers, normalization and false q-axis lock |
| 构网稳定 / GFM stability | [Parallel VSG acceleration damping](reproductions/2021_parallel_vsg_acceleration) | 频响、极点与小负荷阶跃 / Bode response, poles and small load step |
| 构网稳定 / GFM stability | [Synchronverter equilibria](reproductions/2021_synchronverter_equilibria) | 平衡点、极点与 P–Q 稳定域 / Equilibria, poles and P–Q stability regions |
| 微网稳定 / Microgrid stability | [DC microgrid droop stability](reproductions/2021_dc_microgrid_droop_stability) | 负荷上限和有限阶跃 / Load limits and finite load steps |
| 电机控制 / Motor control | [PMSM current-constrained control](reproductions/2021_pmsm_dob_current_constraint) | 独立方程模型与表 II 差异 / Equation model and Table II discrepancy |
| 实时仿真 / Real-time simulation | [LLC direct mapping](reproductions/2021_dmm_llc_resonant_converter) | 整流模式、0.6 秒序列及离线定点核对 / Rectifier modes, 0.6 s sequence and offline fixed-point checks |
| 实时仿真 / Real-time simulation | [Grid-tied inverter EMT](reproductions/2022_grid_tied_inverter_emt_model_comparison) | 电压插值、载波边带与近谐振步长 / Voltage interpolation, carrier sidebands and time steps near resonance |
| 并网稳定 / Grid synchronization | [GFM/GFL single-inverter duality](reproductions/2022_gfm_gfl_duality) | 六组根轨迹，及推断阻值下的 GFL 网强切换 / Six root-locus sweeps and the GFL transient with inferred resistance |
| 微网稳定 / Microgrid stability | [DC microgrid with constant power loads](reproductions/2017_dc_microgrid_robust_cpl) | 九节点和八节点证书、四组电压复算及 440 V 工况差异 / Nine- and eight-bus certificates, four voltage replays, and the 440 V discrepancy |
| 构网稳定 / GFM stability | [Circular current limiter](reproductions/2022_gfm_circular_current_limiter) | 功角、10 kHz 采样与 450/650 ms 滑相对照 / Power angle, 10 kHz sampling, and 450/650 ms slip cases |
| 并网稳定 / Grid synchronization | [PLL transient stability](reproductions/2020_pll_transient_stability) | 临界阻尼差异、相图与 600 ms 跌落 / Critical-damping discrepancy, phase portraits and 600 ms sags |
| 构网稳定 / GFM stability | [VSG acceleration voltage compensation](reproductions/2022_vsg_avr_transient) | 电压环、增益区间和电流裕度 / Voltage loop, gain interval and current headroom |
| 构网稳定 / GFM stability | [VSG virtual resistance](reproductions/2022_vsg_virtual_resistance) | 跌落、降额边界及电抗舍入敏感性 / Sags, derating limits and reactance-rounding sensitivity |
| 电磁暂态 / EMT | [PWM-SMC with LCL filter](reproductions/2020_pwm_smc_lcl) | 谐振、给定电流跟踪与离散稳定边界 / Resonance, reference tracking and sampled-loop stability |

各目录包含冻结配置、开源实现、计算结果与验证记录。以上范围均为计算证据，原硬件实验未得到定量复现。

[PMSM 延时抑制滑模观测器](reproductions/2020_pmsm_delay_smo)已完成资料审计，因缺少关键输入暂缓仿真。

以下资料审计记录了原实验的参数缺口。其中 MAESO 已另行公开固定转速观测器与电流优化复跑包。[DC–DC 健康指标数字孪生](reproductions/2021_buck_dt_health/reports/REPORT.md)、[参数鲁棒性 PMSM 预测电流控制](reproductions/2019_pmsm_mpcc_robust/reports/REPORT.md)、[MAESO 辅助 PMSM 预测电流控制](reproductions/2023_pmsm_maeso_mpcc/reports/REPORT.md)。可在[投稿页](https://reprogrid.org/submit/)提供可分享的资料。

## 增加论文

研究交接索引按 DOI 汇总候选、模型和原文对照。通过复跑的公开交付位于 `reproductions/`，对应目录内提供运行说明、代码、结果及各自的对照范围。新包从 ZIP 解压复跑后发布，中英文官网再链接到已核验的 Git 提交。可通过[投稿入口](https://reprogrid.org/submit/)提交论文与可分享的复跑材料。

[期刊配置](platform_spec.json)记录目录优先收录的期刊。原始论文、引用数据和第三方实现遵循各自来源的条款。项目自有软件使用 [MIT 许可证](LICENSE)。

## 原生电路工程 · Native circuits

17 篇研究的 74 个可编辑电路工程附有控制代码、波形核验和结果图。Each paper specifies its validated scope and outstanding experimental conditions. [工程目录与下载 · Projects and downloads](workbench/native-circuits/README.md)

[功率电路与论文控制器的闭环复跑 · Closed-loop circuits and source comparisons](workbench/closed-loop/README.md)
