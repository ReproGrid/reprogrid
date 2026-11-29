# Closed-loop workbench study

Four original return/escape classifications are recovered in physical coordinates at two PV operating-point assumptions. The storage returns to 300 V after 295→300 V and 1→1.3 Ω. It loses admissible duty after 285→300 V and 1.3→1 Ω; with the Table I powers the terminal settles at 209.10 V and battery output power falls below 0.002 W. The two stable transitions settle at 34.35 and 19.10 kW. Physical event classifications are counted once each; no modal-coordinate reconstruction is claimed.

The paper does not supply the actual PV MPP reference or a full array I–V curve. The primary linearization infers MPP from printed array power and conductance. Independent Kyocera KC200GT nominal data give a different input operating point and 202.06 V after protection, with all four classifications unchanged. Exact blocking delay, switching energy, PWM frequency and modal eigenvector normalization are unavailable. The protection model prevents reverse current through the disabled power stage; its post-trip command is not a measured duty ratio.

两种光伏工作点假设下，物理电路均重得四种原文事件的回归或脱离分类。295→300 V、1→1.3 Ω 后储能端回到 300 V。285→300 V、1.3→1 Ω 后占空比越界触发闭锁；按表 I 功率，储能端降至 209.10 V，末段输出功率绝对值小于 0.002 W。两个稳定切换分别落在 34.35 kW 和 19.10 kW。按四个不同物理事件计数，模态变换坐标未在本电路复建。

论文缺实际光伏最大功率点电压参考和完整阵列 I–V 曲线。主算例从表 I 阵列功率及电导反求最大功率点，独立 KC200GT 额定数据给出另一输入工作点，闭锁后电压变为 202.06 V，四个定性分类均相同。缺实装闭锁延迟、开关损耗、PWM 频率及模态特征向量归一化。模型对已闭锁功率级实施反向电流隔离，闭锁后持续演算的控制指令不可解释为实测占空比。

Figs. 2, 3 and 6 and Tables I and II. Each PV array has a local I–V source, input capacitor, controlled buck, physical choke, terminal capacitor and resistive feeder. The 100 V storage provides a bidirectional boost with the printed PI and current damping. Event time is shifted from 3 s to 0.02 s after initializing the pre-event equilibrium. As in the source, loss of admissible duty blocks the storage stage. The passive freewheeling diode, output capacitor and resistive feeder stay connected. MPPT is held at its operating point as prescribed by Sec. II-A for this fast model.

[Paper](https://doi.org/10.1109/TSG.2020.2964583) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
