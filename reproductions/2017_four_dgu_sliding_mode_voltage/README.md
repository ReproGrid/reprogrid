# Before-switch currents and PI integral initialization in the four-DGU ring

Tables I–III and Fig. 3(a), accepted PDF pp. 6–7. Under the original gains and switches at 40 and 60 ms, eight cases with the outer voltage PI integral initialized to zero yield 162.177–162.308 V in the 73–88 ms window, within 162.216 ±0.3 V. Eight equilibrium-preloaded cases yield 162.628–162.758 V and miss the same band. Earlier four-bus voltage readouts at 3–35 ms have root-mean-square errors of 0.10–0.70 V for zero outer integral versus 3.57–4.26 V for preloading. These earlier values were kept separate from the post-switch comparison.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 6–7 页表 I–III、图 3(a) 给出环网参数与 40、60 ms 的两次切换。保留增益和原判据，外电压 PI 积分从零启动的 8 个工况在 73–88 ms 得到 162.177–162.308 V，均进入 162.216 ±0.3 V。平衡点预充的 8 个工况给出 162.628–162.758 V，均超差。另取切换前 3–35 ms 的四台电压读数，清零组均方根误差 0.10–0.70 V，预充组为 3.57–4.26 V。

[Decentralized Sliding Mode Control of Islanded AC Microgrids With Arbitrary Topology](https://doi.org/10.1109/TIE.2017.2694346)
