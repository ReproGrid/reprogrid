# Medium-Voltage Converter Solution With Modular Multilevel Structure and Decentralized Energy Storage Integration for High-Power Wind Turbines

[Paper DOI](https://doi.org/10.1109/TPEL.2021.3077501)

An independent numerical reproduction by ReproGrid. The [result table](reports/REPORT.md) records the paper value, recomputed value, tolerance and operating conditions for each selected comparison.

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.
