# Frequency and rate of change under a 2.5 kW load step

Run from the extracted package using Python 3.12.

~~~sh
python -m pip install -r requirements.txt
python src/replay.py
~~~

The default replay regenerates the analytical trajectory, numerical comparison, CSV and figure using a small set of calibrated Fig. 15 observations. To regenerate the source measurements, install PyMuPDF and supply a separately obtained copy of the accepted manuscript. The extractor verifies the PDF hash before reading the two plotted experimental traces and power-step reference.

~~~sh
python src/read_figure.py accepted.pdf results/figure_readings.json
python src/replay.py
~~~

[Accepted manuscript](https://vbn.aau.dk/ws/portalfiles/portal/452682630/FINAL_VERSION.pdf) · [Report](reports/REPORT.md) · [DOI](https://doi.org/10.1109/TSG.2021.3102994)
