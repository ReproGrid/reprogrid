# Closed-loop workbench study

Each port adjusts its switching frequency using its own voltage and current. Scope graticules in Figs. 9 and 10 give load increments of about 100.2 and 100.3 W. After the full step the cycle-averaged circuits settle to about 0.074 W of net ultracapacitor power. Separate 12-MOSFET runs initialized at 100 W give 0.335/0.291 W at 152/110 µH with 2048 gate ticks per carrier. Both refined runs also meet 0 ± 1 W.

The complete six-second step uses cycle-averaged ports. Individual transistor runs cover the initial transient and independent steady-state windows. Absolute initial load, storage voltages, remaining winding leakages, dead time and device losses are incomplete. Leakage, clock and storage capacitance sensitivities are recorded. Coarse switching clocks can exceed the 1 W bound. Original hardware samples are unavailable.

三个端口仅凭各自测得的电压、电流调节开关频率。按图 9、10 的示波格线独立读得负载增量约 100.2、100.3 W。周期平均模型经历完整阶跃后，储能电容的净功率均约 0.074 W。12 管开关电路另从 100 W 工作点复跑，2048 格载波下，152/110 µH 的残余功率分别为 0.335/0.291 W，步长减半仍通过 0 ± 1 W。

完整 6 秒阶跃采用周期平均端口，逐管模型覆盖切换初段和独立稳态窗口。原始绝对负荷、两个储能源电压、其余绕组漏感、死区和器件损耗未完整给出。扫了漏感、开关时钟及储能电容。粗时钟的稳态偏差可超过 1 W，硬件原始波形尚未取得。

Figs. 9–11 and Table I. Three 20 kHz bridges at 1:1:1, local measured power and 100 V/470 µF bus voltage. H=1.67, D=5, Kp=2 and Ki=5. Independent storage voltages and omitted winding data are documented.

[Paper](https://doi.org/10.1109/tpel.2026.3669191) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
