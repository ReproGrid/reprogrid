# Winding design and terminal measurements

The five original 36-slot dual-layer layouts are wired tooth by tooth. The 40-pole generator’s three measured winding EMFs give 0.9452136366 at both solver steps, within 0.945214 ± 0.0000005. The other four layouts are reported separately. Table III frequencies correspond to 32.032 electrical Hz, or 192.192 rpm for the 20-pole generator; the separate 150 rpm rating implies 25 Hz.

The winding and vibration study specifies a prescribed shaft and no feedback control law. Slot-side EMF is normalized to 1 V per side at rated speed. Electrical loading and R/L per side are sensitivity assumptions. Magnetic-field data, structural damping, assembly conditions and acoustic power measurements remain insufficient for independent vibration or sound-level amplitudes.

原图五套 36 槽双层绕组已逐槽搭建。40 极机从三相端口感应电势得到绕组系数 0.9452136366，正常与半步长均达到 0.945214 ± 0.0000005；另四种极数也逐项列出。表 III 的频率对应 32.032 Hz 电频，即 20 极机 192.192 rpm；额定 150 rpm 对应 25 Hz。

原论文是绕组和振动设计比较，未给定反馈控制器。绕组端口电势以额定速度下每导体边 1 V 归一化。负载、每边 R/L 是电路灵敏度设定。原磁场、结构阻尼、装配边界和声功率原始数据不足，尚未独立重建绝对振动和噪声幅值。

All 36 teeth and both slot layers in the published Fig. 1 are transcribed. Adjacent signed sides connect into 12 series tooth coils per phase on a prescribed shaft. Extract the fundamental of the measured summed winding EMF and divide by the measured ideal series amplitude.

[Paper](https://doi.org/10.1109/tte.2018.2886429) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
