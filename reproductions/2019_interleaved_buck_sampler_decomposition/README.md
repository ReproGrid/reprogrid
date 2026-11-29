# Interleaved buck converter at the operating point of Table II

Run the averaged converter model with two offset samplers, delayed held duties, and a digital PI in each phase.

~~~sh
python -m pip install -r requirements.txt
python src/replay.py
~~~

The script regenerates the full delay/capacitance sweep, a PNG, the three original comparisons and a conditional two-parameter fit. The sweep may take several seconds. [Report](reports/REPORT.md) · [Paper](https://doi.org/10.1109/TIE.2018.2854585)
