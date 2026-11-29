# A three-cycle RoCoF measurement for the islanded VSG

Fig. 7(b), Table II, accepted PDF p. 5. The paper refers to Bugdal et al. (2006) for RoCoF calculation. That method compares frequency values three cycles apart, giving 60 ms at 50 Hz. Using displayed current-to-60-ms-earlier slopes gives approximately −7.615, −7.607 and −7.650 rad/s² on the three source curves, consistent with their labels. Under J = 70, D = 350 and a 600 W step, the independent model predicts −8.571 rad/s² instantaneously or −7.405 rad/s² over 60 ms, versus the RFF1 label of −7.68 ±0.2 rad/s². The finite-window model still falls outside tolerance.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 5 页的图 7(b)、表 II 与引用的 Bugdal 等（2006）给出了测量依据。该方法用相隔三个周期的频率求差，50 Hz 时为 60 ms。由三条原图曲线分别读得约 −7.615、−7.607、−7.650 rad/s²，均与各自标注相容。对 J = 70、D = 350、600 W 负载阶跃的独立模型，瞬时导数为 −8.571 rad/s²，三周期斜率为 −7.405 rad/s²，后者仍超出 RFF1 的 −7.68 ±0.2 rad/s² 判据。

[A Reference-Feedforward-Based Damping Method for Virtual Synchronous Generator Control](https://doi.org/10.1109/TPEL.2022.3152358)
