# Five-switch LLC operating points

ReproGrid reconstructed the switching period of each of the four published steady-state scope captures and evaluated the tank model at those frequencies. The downloadable data include the measured edge spacings, component assumptions, output-voltage residuals and a Mode 3 AC current-ratio check. [Research report](reports/REPORT.md) · [Original article](https://doi.org/10.1109/TPEL.2018.2875058)

本包核对图 6–9 的开关频率和图 8 的电流比，给出四种工况的独立谐振腔模型、结果图和逐项电压误差。读者可直接使用包内的聚合读数复算。

Run from this directory in Python 3.12.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

Outputs are written to `results/` and `figures/`. To reproduce the optional pixel measurements from a separately obtained source PDF, install PyMuPDF and Pillow, then run `python src/read_scope.py paper.pdf`. The optional reader is tied to the IEEE five-page edition, PDF SHA-256 `bbb924dc70a3f6332e819112c9097535287ff0036f0448a73e943c53e0be93c5`.
