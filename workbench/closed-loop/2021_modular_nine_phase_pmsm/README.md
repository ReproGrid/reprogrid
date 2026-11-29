# Closed-loop workbench study

Fig. 13 torque reversal of the nine-phase PMSM at 1,500 rpm and 450 V. Nine switched legs feed three star windings at 15° displacement with common magnetizing branches. The modular dq current regulators and voltage decoupler close the PWM loop. At 5 kHz switching, 10 kHz double-edge sampling and 6 µs dead time, final-cycle torque was 12.458 N·m (12.457 at half step), within 12.50 ± 0.15 N·m.

PI gains were reconstructed from the stated 600 Hz/20% design. Integrator limiting, on-state losses and sample phase are independent implementation choices. Full measured traces, speed mode and winding-outage tests remain open.

图 13 的 1500 rpm、450 V 九相电机转矩反向。三个星接绕组与九个开关桥臂按 15° 布置、共用励磁支路，母线电压经原模块化电流反馈和电压解耦生成 PWM。5 kHz 开关、10 kHz 双边采样、6 µs 死区下，末个电周期平均转矩 12.458 N·m，半步长 12.457 N·m，均在登记的 12.50 ± 0.15 N·m 内。

PI 增益由文中 600 Hz 和 20% 设计目标反算。退饱和、器件导通损耗和采样相位采用独立实现；未对照原始逐点实验波形、速度调节工况及失去一组绕组后的故障试验。

Fig. 13 torque reversal at 1500 rpm, 450 V, sampled at 10 kHz with 5 kHz double-edge SVPWM and 6 µs dead time. Three isolated star sets displaced 15° with individual R/L leakage and a common two-axis magnetizing network. A speed-controlled prime mover fixes shaft motion in this torque-mode test.

[Paper](https://doi.org/10.1109/tie.2020.3026271) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
