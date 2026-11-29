# Reconstructing the shared feeder of inverters 1 and 2

Table I and Fig. 6(a–b), accepted PDF p. 7; Fig. 7(a). Inverter 2 connects through feeder 2 to the terminal of inverter 1. Feeder 1 carries both currents to the common bus. With three 5 kW inverters, the original line impedances and a 230 V RMS source, the calculated inverter-1 phase peak is 330.040 V versus 330.5 ± 0.7 V. Halving the grid impedance at 6 s and then feeder 1 at 9 s gives 328.847 and 327.671 V versus 329.2 and 327.95 V. The two additional checkpoints use the same ±0.7 V criterion.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 7 页图 6(a–b)、表 I 及图 7(a) 给出了接线和工况。变流器 2 先经过馈线 2 接入变流器 1 端，两台电流再一起经过馈线 1 到公共母线。使用三台各 5 kW、相电压 230 V 有效值和原线路参数，变流器 1 初始峰值从旧独立支路模型的 328.876 V 修正为 330.040 V，符合原判据 330.5 ±0.7 V。6 s 网阻减半、9 s 馈线 1 阻抗再减半后得到 328.847、327.671 V，对应原文 329.2、327.95 V，新增两项也按同一容差通过。

[Communication-Free Equivalent Grid Impedance Estimation Technique for Multi-Inverter Systems](https://doi.org/10.1109/TIE.2022.3159921)
