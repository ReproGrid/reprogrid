# An Improved Virtual Inertia Control for Three-Phase Voltage Source Converters Connected to a Weak Grid

[Paper DOI](https://doi.org/10.1109/TPEL.2018.2885513)

**Correction to the ReproGrid model.** We separated the current coefficient in Eq. (13) from the total inductance. Two comparisons now await confirmation of the current used for Fig. 14. See the [bilingual report](reports/REPORT.md) and [numerical sensitivity](results/source_comparisons.json).

**复现代码更正。** 已分开电流系数与总电感。图 14 的两项裕度对照改为待确认，详见[中英文说明](reports/REPORT.md)。

## Run

From this directory, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python src/reproduce.py --out replayed
```

Compare the generated metrics and numerical arrays with the [recorded results](results/). The script performs this check automatically. The figure can be regenerated with `python src/render_result.py` when that file is included.

Run `python src/current_check.py` for the signed current cases, inverse calculation and independent nodal checks. A successful replay checks the software and the recorded conditional outputs.
