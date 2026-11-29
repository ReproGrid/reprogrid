# SiC commutation timing windows

Reconstruct the Figure 20 timing windows from measured voltage crossings and compare the two-device charging model across current and capacitance. The source paper describes the test at 600 V, 2 A and 50 kHz. [Research report](reports/REPORT.md) · [Paper](https://doi.org/10.1109/TPEL.2016.2645578)

本包把示波器两游标之间的时间拆为三个区段，分别核对完整间隔和中间电压上升段。包内附有可重新计算的读数与参数图。

Run with Python 3.12 from this directory.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

Optional pixel extraction uses PyMuPDF and Pillow. Run `python src/read_scope.py paper.pdf` with a separately obtained PDF matching SHA-256 `88cc1bbd7653d262017fb563bdc3850b8b481f4625facf8f1a3c6909bb1a5848`. The included aggregate readings suffice to reproduce the figure and results.
