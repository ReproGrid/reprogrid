# Grid Inertia and Damping Support Enabled by Proposed Virtual Inductance Control for Grid-Forming Virtual Synchronous Generator

[Paper DOI](https://doi.org/10.1109/TPEL.2022.3203049)

An independent numerical reproduction by ReproGrid. The [result table](reports/REPORT.md) records the paper value, recomputed value, tolerance and operating conditions for each selected comparison.

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.
