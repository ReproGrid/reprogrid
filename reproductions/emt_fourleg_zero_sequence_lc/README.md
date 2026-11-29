# Shared parameters of the four-leg zero-sequence filter

The original resonance and the two 50 Hz voltages constrain the same neutral filter. This release solves their original tolerance intervals jointly and maps the admissible inductance and capacitance. [Report](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TIE.2024.3374399)

本包检验一个共同的参数组能否同时满足谐振频率和两项电压。请在 Python 3.12 环境中从本目录运行。

```sh
python -m pip install -r requirements.txt
python src/replay.py
```
