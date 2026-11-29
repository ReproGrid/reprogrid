# Closed-loop workbench study

Two averaged boost stages with 2 mH chokes, 500 µF capacitors and unequal R–L feeders close both inner PI loops and the local frequency/reactive-power feedback. At 0.7/1.7 s load insertions, source-1 median currents reached 4.807/7.367 A; the first frequency drop was 0.572 Hz. Under the stated quadrature estimator all six Fig. 6/8 comparisons passed at 5 and 2.5 µs, with 392.1–408.4 V at the source terminals and positive choke currents.

200 V inputs, 350 Hz/2.5 kHz loop bandwidths, initial 800 W and the power estimator are reconstructed. Changing the quadrature coefficient from 0.2 to 0.1 missed two frequency comparisons; 0.4 lost the operating point. The result is conditional on one stable implementation. Pointwise transients, switching losses, other cases and hardware remain open.

两路平均升压级接入 2 mH、500 µF 与不对称 R–L 馈线，以各自本地测量驱动双 PI 和频率/无功反馈。0.7、1.7 s 两次投切后，支路 1 的窗口电流为 4.807、7.367 A，首阶频降 0.572 Hz。选定的正交估计器下，图 6、8 登记的六项在 5、2.5 µs 步长均通过；两台端电压始终介于 392.1–408.4 V，电感电流保持为正。

输入 200 V、两级带宽 350 Hz/2.5 kHz、初载 800 W 与功率估算器为重建条件。正交估计系数从 0.2 改为 0.1 时两项频率指标超差，改为 0.4 时工作点丢失。上述结果限于一个稳定实现；逐点瞬态、开关损耗、其他案例和实物尚待验证。

Table II, Case I, Figs. 6 and 8. Equal-rated averaged boost stages with measured local voltage, line current, 2.5 V sinusoidal injection and the printed frequency/reactive-power droops. Two switchable resistive branches correspond to 3.2 and 2 kW at 400 V.

[Paper](https://doi.org/10.1109/tpel.2016.2632441) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
