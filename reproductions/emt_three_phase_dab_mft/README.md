# Full-load waveforms of a three-phase dual-active bridge

This release extracts the actual interbridge lag, phase current and a primary-power estimate from Figure 14. A periodic six-coordinate model checks the operating point and tests the sensitivity to unreported cable leakage. [Numerical report](reports/REPORT.md) · [Article](https://doi.org/10.1109/TPWRD.2020.2995879)

复算完整周期时，用图 14 的五次电压切换确定桥间时差，再独立检验电流和功率。图中的导线电感属于反求结果。

From this directory with Python 3.12, run

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The optional `src/read_figure.py` takes a separately obtained PDF and requires PyMuPDF. The packaged points and summary measurements suffice for the default calculation.
