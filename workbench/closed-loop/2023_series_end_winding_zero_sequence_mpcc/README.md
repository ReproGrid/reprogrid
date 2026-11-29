# Closed-loop workbench study

Four native switch legs feed series-end windings, with measured phase currents closing all four predictive controllers. At 100 rpm and 0.4 N·m, refined scheme II gives phase-A THD of 54.67% and 55.08% against 53.9 ± 2.5 percentage points. Per-method results and all five speed/load cases are retained.

Bench FFT bandwidth, dead time, speed PI, carrier sample phase and device behavior are unavailable. A dynamometer imposes speed; the stated load determines the current reference. Schemes I, III and IV do not all satisfy their individual registered bands under refinement. Bus voltage and model inductance are swept separately.

按图 1 建立四桥臂串联端绕组，三相端电流驱动四种预测控制器。100 rpm、0.4 N·m 的方案 II 细化两步长 A 相 THD 为 54.67% 和 55.08%，对照 53.9 ± 2.5 个百分点。各方法单列，五个工况均含相电流与零序电流。

试验 FFT 带宽、死区、速度 PI、采样载波相位和器件特性未知。原文实验重构了速度闭环，当前固定转速模拟测功机，采用台架转矩计算 q 轴参考。方案 I、III、IV 未随加密全部达到各自原容差。另扫母线电压和控制电感。

Four physical switching legs feed three open-ended windings in series. The native salient motor and independent third-harmonic R-L zero-axis winding preserve actual terminal current feedback. Modes I–IV and five source speed/load points; SI Table III values, 48 V, 20 kHz.

[Paper](https://doi.org/10.1109/tte.2022.3220591) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
