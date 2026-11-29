# The pre-step reactive power changes the weak-grid mode

Figs. 1, 6 and 7, accepted PDF pp. 5–6. Fig. 6 shows PCC voltage 1.0000 pu, active injection 1.0000 pu and reactive injection +0.35487 pu before the step. With the PCC-aligned frame these imply iq = −0.35487 pu. The nine-state model at Rg = 0.08 pu and Xg = 0.8 pu then gives an unstable mode at 5.2263 Hz, inside the frozen 5.0 ±0.35 Hz criterion. Separate post-step readings from voltage, P and Q give 5.446, 5.438 and 5.420 Hz. Transferring the Fig. 4 strong-grid iq of +0.05 pu to the weak grid instead gives a stable 5.6139 Hz mode.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿图 1、6、7 给出变流器和弱网工况。图 6 阶跃前的 PCC 电压为 1.0000 pu，有功注入为 1.0000 pu，无功注入为 +0.35487 pu；以 PCC 电压对齐坐标，得到 iq = −0.35487 pu。在 Rg = 0.08 pu、Xg = 0.8 pu 时，九态模型给出 5.2263 Hz 不稳定模态，进入原判据 5.0 ±0.35 Hz。阶跃后另行从电压、有功和无功曲线读得 5.446、5.438、5.420 Hz。此前将图 4 强网试验的 iq = +0.05 pu 沿用到弱网，得到 5.6139 Hz 的稳定模态。

[Time-Domain Measurement-Based $DQ$-Frame Admittance Model Identification for Inverter-Based Resources](https://doi.org/10.1109/TPWRS.2020.3040360)
