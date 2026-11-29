# Closed-loop workbench study

The three-phase switched VSI, LCL filter, discrete PR controller and one-sample delay reproduce the Fig. 18 phase-A current step. Fundamental amplitudes are 12.861 and 6.431 A versus 12.86 and 6.43 A in the paper, each within ±0.65 A.

This circuit feeds back the electrical states directly and uses an assumed 10 rad/s PR cutoff. The grid-current-only observer, weak-grid robustness and pointwise bench currents remain open.

图 18 的三相两电平开关桥、LCL 滤波器、离散 PR 控制及一拍延迟均在工作台求解。电流阶跃前后 A 相基波幅值分别为 12.861 和 6.431 A，原图为 12.86 和 6.43 A，各容差 ±0.65 A。

本工况直接反馈电气状态，PR 截止取假设 10 rad/s。仅用电网电流的观测器实现、弱网鲁棒性、台架采样和瞬时电流误差仍待核验。

Fig. 18, 350 V DC, 110 V rms grid, 50 Hz, two 1.2 mH inductors and a 6 µF capacitor, 12 kHz sampling. Measure the 50 Hz least-squares amplitude over 60–100 ms and 160–200 ms.

[Paper](https://doi.org/10.1109/tpel.2020.2990496) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
