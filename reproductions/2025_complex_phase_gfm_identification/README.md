# Complex-Phase, Data-Driven Identification of Grid-Forming Inverter Dynamics

[Paper DOI](https://doi.org/10.1109/TSG.2025.3591891)

An independent numerical reproduction by ReproGrid. The [result table](reports/REPORT.md) records the paper value, recomputed value, tolerance and operating conditions for each selected comparison.

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.

The offline electrical input data are from Anna Büttner and Hans Würfel, Zenodo DOI 10.5281/zenodo.13693388, CC BY 4.0. See [data attribution and transformation details](data/ATTRIBUTION.md). The measured channels in the results retain the upstream license.
