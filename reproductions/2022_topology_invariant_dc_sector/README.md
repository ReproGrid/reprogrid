# Two stability boundaries in the two-bus example

Fig. 6 and Eqs. (26)–(30), accepted PDF p. 7. The figure’s 7.59 rad/s is a decentralized phase criterion at α = 0.871. Evaluating the load and line phases at that gain gives 7.58797 rad/s, inside the original ±0.1 rad/s band. The centralized and certificate gains are 20.77449 and 18.08366; their ratio is 0.870474. All four registered comparisons pass their original tolerances. The earlier 7.82642 rad/s is the centralized eigenfrequency at α = 1.

Use Python 3.12 and install the dependencies, then run

```sh
python -m pip install -r requirements.txt
python src/reproduce.py
```

The program regenerates `results/diagnostic.json` and `figures/diagnostic.png`. Original comparison values and tolerances are preserved in `inputs/frozen.json`. See the [full report](reports/REPORT.md) for the numerical method and remaining evidence gaps.

原稿 PDF 第 7 页图 6 与式 (26)–(30) 对应两种边界。图中的 7.59 rad/s 是 α = 0.871 时的分散式相位判据；按该工况复算为 7.58797 rad/s，进入原 ±0.1 rad/s 容差。集中式与证书临界增益分别为 20.77449、18.08366，其比值为 0.870474。四个已登记的对照项均按原容差通过。此前的 7.82642 rad/s 对应 α = 1 的集中式特征根。

[Network Topology Invariant Stability Certificates for DC Microgrids With Arbitrary Load Dynamics](https://doi.org/10.1109/TPWRS.2021.3110803)
