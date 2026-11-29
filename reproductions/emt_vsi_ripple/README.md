# Switching ripple in five- and seven-phase inverters

Recompute the DC-link ripple at eight experimental SPWM operating points, with the 6 µs dead time documented for the prototype. The numerical comparison uses peak-to-peak ripple measured from the plotted experimental traces. [Report](reports/REPORT.md) · [Original paper](https://doi.org/10.1109/TPEL.2019.2936429)

从五相和七相逆变器的八个实验子图读出母线纹波，与含死区的独立时域模型逐项对照。包内保留各工况读数、不同积分步长的结果和计算图。

Run from this directory with Python 3.12.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The independent model takes about a minute on a laptop. For the optional extraction of experimental measurements, install PyMuPDF and run `python src/read_panels.py paper.pdf` with the separately obtained article, SHA-256 `d68b3c180a9bcf8d5b0e0f42c17a49e5d2bfdb835887fbbf5acb5de6b5ad9d1b`.
