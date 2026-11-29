# Space Vector Pulsewidth Modulation Based on a Novel Digital Coordinate Transformation for Multilevel Inverters Eliminating Common-Mode Voltages

Independent numerical study of Pole voltage (V), Current (A). Each comparison identifies its source and operating conditions in the report.

独立数值算例覆盖15 电平二进制 CHB 零共模调制。报告逐项列明原文位置、计算值和原先冻结的容差。

## Run

Use Python 3.12 with the pinned package versions. Run these commands from this directory.

```sh
python -m pip install -r requirements.txt
python src/replay.py --out replay-output
python src/plot.py --results replay-output --out replay-figures/model_response.png
```

The [protocol](configs/protocol.json) contains the operating assumptions, frozen tolerances and column names for each numerical array. The [report](reports/REPORT.md) links each paper comparison to the relevant source location. The numerical outputs, traces and figures are independently generated. [Paper](https://doi.org/10.1109/tie.2024.3357843)
