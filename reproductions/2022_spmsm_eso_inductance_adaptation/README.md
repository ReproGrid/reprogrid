# Disturbance-estimate bandwidth at the published sample period

Reproduction for DOI 10.1109/TIE.2021.3095816. The package evaluates the lumped-disturbance channel of a decoupled current-observer axis at a fixed inductance estimate. See [the report](reports/REPORT.md) for the original comparisons, sensitivity and hardware evidence gap.

From the extracted package run

~~~sh
python -m pip install -r requirements.txt
python src/replay.py
~~~

The script writes a numerical JSON, a sample-period and gain sweep in CSV, and the two-panel figure.
