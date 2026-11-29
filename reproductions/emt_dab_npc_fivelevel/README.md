# Five-level DAB current reconstructed from bridge voltages

This calculation uses electrical switching intervals and voltage plateaus read from six experimental figures. None of the measured current peaks is used to set the timing or inductance. [Report](reports/REPORT.md) · [Article](https://doi.org/10.1109/TPEL.2023.3235938)

包内给出六个工况的桥电压电平、持续时间与逐项电流误差。可直接从这些参数复算，无需论文原图。

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

Use Python 3.12. For the optional source measurement, install PyMuPDF and Pillow and run `python src/read_scope.py paper.pdf` with the separately obtained source PDF matching SHA-256 `e75b44c90eae00431bff1f849ac4b5a4aa3dae910128bbd9690cd0993f162091`.
