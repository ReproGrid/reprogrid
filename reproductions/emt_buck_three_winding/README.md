# Three coupled buck converters at 40% duty

Recompute the periodic operating point at two assumed output capacitances, the winding volt-second balance of a switched simulation, and the measured rising/falling apparent inductance intervals. [Report](reports/REPORT.md) · [Article](https://doi.org/10.1109/TIE.2019.2962399)

本包区分三路标称电压、硬件绕组斜率和数值仿真。运行后生成周期纹波图与逐绕组比较。

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

Use Python 3.12. The aggregated simulated measurements used to audit the earlier engine are in `results/native_summary.json`. The independent periodic circuit and all comparisons are recomputed from the package.
