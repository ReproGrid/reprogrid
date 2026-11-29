# Closed-loop workbench study

Fig. 16 applies and releases 5.8 N·m on the shaft of a three-phase motor with an averaged bridge, FCL, CCL and independent back-EMF PLL. At the assumed 540 V bus and 0.003 N·m·s/rad friction, median loaded d-axis current is −0.00349/−0.03144 A at 450/4,500 rpm; half steps give −0.00206/−0.01853 A, within the registered 0 ± 0.05 A.

Bus voltage, friction and the original estimator are unspecified. The rated-speed case misses tolerance at 400 V, and coarse time steps also miss there. Both are retained. Load edge times are read from the figure. PWM harmonics, pointwise bench traces and starting tests remain open. The target register lists Fig. 14; the stated 450/4,500 rpm load experiment is Fig. 16.

图 16 的 5.8 N·m 加载/卸载采用带转轴电机、三相平均桥、FCL、CCL 和独立反电势 PLL。假设 540 V 及 0.003 N·m·s/rad 摩擦，450 与 4500 rpm 的加载平台 d 轴电流中位数为 −0.00349 和 −0.03144 A，半步长为 −0.00206 和 −0.01853 A，均在已登记的 0 ± 0.05 A 内。

母线、摩擦和原转子估计器细节缺失。400 V 下额定转速掉出容差；粗时间步长在额定转速也超差，已保留。加载边沿时间取自图，稳态指标通过不代表开关谐波、逐点实验波形或起动试验均已验证。交接登记误写图 14，450/4500 rpm 这组原图为图 16。

Fig. 16 stand-alone I-f test, table I SPMSM, 450/4500 rpm, 5.8 N m load and release. Electrical drive has FCL, CCL, sampled PI currents, independent sensorless back-EMF PLL and a dynamic shaft. Registered metric is the loaded-plateau median rotor d-axis current.

[Paper](https://doi.org/10.1109/tpel.2023.3246361) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
