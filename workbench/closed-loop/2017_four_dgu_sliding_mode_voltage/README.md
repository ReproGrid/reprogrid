# Closed-loop workbench study

Four three-phase LC-filtered DGUs and four RL lines close the local voltage loops. The DGU2 reference changes at 40 ms and DGU4 load changes at 60 ms. All four sliding-mode windows and both held-out cascaded-PI windows with zero outer integrator preload meet their registered tolerances.

The relay clock, gain selection and full initial states are unspecified. Preloading the outer PI integrator gives 162.624 V versus the registered early 162.216 ± 0.300 V. Averaged bridges implement the commanded AC voltage. Third-order control and hardware ripple remain open.

四台 DGU 的三相滤波器和四条实际 RL 线路接入本地电压反馈。按原文在 40 ms 改变 DGU2 的参考电压、60 ms 改变 DGU4 的负荷。SSOSM 的四个读图时间窗及零外环积分初态的串级 PI 两个留出时间窗，均在原容差内。

原文未给继电采样、增益选择及完整初态。PI 外环积分预置到稳态时，早期电压为 162.624 V，超过原图 162.216 ± 0.300 V。交流端采用平均桥，直流供电上下限仅保证 ±1000 V 控制权；第三阶控制及硬件开关纹波未验证。

Tables I–III and Fig. 2; Fig. 3(a,c). Primary controller interval 5 µs, alpha=1 and initial capacitor voltage 98% of equilibrium. Alternative relay intervals/gains are included. The zero outer-integrator state was previously selected on independent pre-switch data.

[Paper](https://doi.org/10.1109/tie.2017.2694346) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
