# Which voltage base explains the feeder validation table?

Section II and Table IV, accepted PDF pp. 3 and 8. The reported 12.47 kV line-to-line rating gives a 7199.56 V phase base. With this base, 14 of 15 percentage errors round to the printed digits. The 7681 V and 7614 V entries at Bus 4b differ by 67 V, yielding 0.93061% on the nominal base or 0.87228% on the full-model value. Both miss 0.055% ±0.02 percentage points. The printed percentage implies about 3.96 V on the nominal base.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 3、8 页给出 12.47 kV 线电压额定值及表 IV 逐相对照。换算得到相电压基值 7199.56 V；以该基值计算，15 个误差值中 14 个舍入后逐项吻合。4 号节点 b 相的 7681 V 与 7614 V 相差 67 V，按额定基值为 0.93061%，按完整模型电压归一化为 0.87228%。两者均超出原判据 0.055% ±0.02 个百分点。原误差栏若按额定基值反推则只相差约 3.96 V。

[Improving the Performance of Integrated Power-Hardware-in-the-Loop and Quasi-Static Time-Series Simulations](https://doi.org/10.1109/TIE.2020.3029465)
