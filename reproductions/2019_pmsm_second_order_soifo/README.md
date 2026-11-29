# Improved Nonlinear Flux Observer-Based Second-Order SOIFO for PMSM Sensorless Control

[Paper DOI](https://doi.org/10.1109/TPEL.2018.2822769)

An independent numerical reproduction by ReproGrid. The [result table](reports/REPORT.md) records the paper value, recomputed value, tolerance and operating conditions for each selected comparison.

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.

The model-only run computes the frequency responses and sampled observer traces without a paper file. To repeat the four Fig. 5 readouts from your own copy of the paper, install PyMuPDF and use `python src/verify_paper.py /path/to/paper.pdf`. The reader checks the SHA-256 of your PDF against the calibrated revision.
