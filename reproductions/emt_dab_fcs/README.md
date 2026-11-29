# DAB finite-control-set load-step recovery

An independent averaged converter predicts two voltage transients from a controller grid inferred using the first current ramp in Fig. 8(a). The source is [Finite Control Set Model Predictive Control for Dual Active Bridge Converter](https://doi.org/10.1109/TIA.2021.3135373).

Install the pinned dependencies with `python -m pip install -r requirements.txt`, then run `python src/replay.py`. Use `--out` to place the two generated outputs elsewhere.

[Comparison report](reports/REPORT.md) · [Reduced figure readings](results/figure8_features.json) · [Predictions and comparisons](results/recovery.json) · [Response figure](figures/recovery.png)

An optional readback accepts a separately obtained copy of the identified accepted manuscript. Install PyMuPDF and Pillow and run `python src/read_figure.py manuscript.pdf features.json`. The figure and original waveforms remain with their publisher.
