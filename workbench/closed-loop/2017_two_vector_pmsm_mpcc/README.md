# Closed-loop workbench study

Four controllers drive the same physical three-phase inverter and PMSM, including two predictive two-vector implementations and an independent deadbeat SVM baseline. All four meet the registered speed and torque checks at 150 and 1500 rpm. At 256 gate ticks per control period and 150 rpm, the voltage-projection two-vector controller reduces total current distortion from about 18.99% to 2.25%, versus 19.72% and 2.12% in Fig. 6. All four startup and load-step trajectories were replayed.

The paper supplies no THD tolerance. At 1500 rpm and 256 gate ticks, two-vector distortion shifts from approximately 13.63% to 14.19% with step refinement, against 13.54% in Fig. 5. The 50 ms count gives about 2.87 kHz versus the reported 3.3 kHz. The speed-loop bandwidth and pulse clock are independent choices. Digitized startup speed, dead time and measured bench currents remain open.

四种控制接入同一台工作台三相逆变器和永磁电机，包括两种双矢量控制及独立的无差拍空间矢量调制。四种控制在 150 和 1500 rpm 的额定转矩工况均通过原工作点判据。将门极时钟分为 256 份时，150 rpm 的电压投影双矢量将电流总畸变从约 18.99% 降至 2.25%，原图为 19.72% 和 2.12%。另复跑了四种启动与加载波形。

原文没有给出电流畸变容差。在 1500 rpm、256 个门极时钟下，双矢量畸变从主步长的约 13.63% 变为半步长的 14.19%，原图为 13.54%。50 ms 计数给出约 2.87 kHz，原文约 3.3 kHz。速度 PI 带宽和 PWM 时钟为独立设定，启动原图逐点速度、死区及实验电流仍待核对。

540 V bridge, measured phase current and shaft speed/angle, 4 pole pairs, 10 N m, 100 microsecond control period. Compare Figs. 4–6. Gate transitions use a 50 ms window and current distortion a 100 ms window through 15 kHz.

[Paper](https://doi.org/10.1109/tia.2017.2690998) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
