# Estimation Algorithm for Current and Temperature of Field Winding in Electrically Excited Synchronous Machines With High-Frequency Brushless Exciters

[Paper DOI](https://doi.org/10.1109/TPEL.2020.3017139)

An independent numerical reproduction by ReproGrid. The [result table](reports/REPORT.md) records the paper value, recomputed value, tolerance and operating conditions for each selected comparison.

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.

This study also requires a C++17 compiler available on the system as `c++` to build its independent switching model.
