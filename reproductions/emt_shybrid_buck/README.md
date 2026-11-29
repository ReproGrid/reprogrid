# Operating point of a cable-fed S-hybrid buck

ReproGrid read switching duty, inductor ripple and the scope measurement readouts from the full-load capture. A periodic state-space model checks both resistive and constant-current load interpretations. [Report](reports/REPORT.md) · [Article](https://doi.org/10.1109/TIE.2019.2897537)

从图 17 读取三个周期、示波器显示的均值和电流纹波，复核负载口径与等效阻抗。运行需要 Python 3.12。

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

To repeat the optional graphic measurements, install Pillow and PyMuPDF and run `python src/read_figure.py paper.pdf` with the independently obtained source, SHA-256 `47ffb766a43a312b359cfc578f3bdbe26ed4805ea07c7c39976db15c16fe00e9`.
