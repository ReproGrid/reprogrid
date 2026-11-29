# Closed-loop workbench study

Four isolated bidirectional switching ports, 500 µH chokes and 10 kHz PWM implement the Fig. 2 SOC-dependent current droop. Starting from the 48 V pre-event state, switching in 500 W gave 47.264 V and 4.178, 4.875, 5.554, 6.238 A at the four battery ports in the 40–50 ms window. All five registered Fig. 3 tests passed at 1 and 0.5 µs.

Internal magnetics, effective turns ratio and control sampling period were unpublished. The model uses a lossless isolated port with unity effective ratio and a 10 µs control update. From 24 V the plateau also passed with an assumed 10 A reference limit; removing it gave an 82 V overshoot. The original startup transient, MPPT, long-time SOC and hardware remain open.

四组隔离双向开关端口、500 µH 电感、10 kHz PWM 和 SOC 自适应下垂按图 2 联动。由原图投切前的 48 V 工作点投入 500 W 后，40–50 ms 平均母线为 47.264 V，四路电池侧电流为 4.178、4.875、5.554、6.238 A。五个登记指标在 1 与 0.5 µs 步长都通过。

桥内磁件、有效变比和控制更新周期未报。采用无损隔离端口、单位有效变比、10 µs 控制周期。在 24 V 冷启动下，另加原额定 10 A 参考限幅后平台仍通过；取消限幅会超调至 82 V。原启动瞬态、MPPT、长时 SOC 与实物均未核实。

Table I and Fig. 3 case 1. Four 24 V isolated, bidirectional power ports feed one 48 V, 10 mF bus, with SOC of 40–70%. Local photovoltaic supply balances household demand. A 500 W communal load connects at 25 ms. The comparison window is 40–50 ms.

[Paper](https://doi.org/10.1109/TPEL.2018.2828538) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
