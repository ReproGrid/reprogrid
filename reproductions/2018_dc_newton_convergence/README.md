# Power bound for a DC Newton convergence certificate

The Table II parameters give h = 0.182643, within 0.1827 ± 0.0001. Solving Eq. (8) with those inputs gives a sufficient-condition power bound of 0.869072 pu against the source’s 1.2406 ± 0.0005 pu.

Taking each printed grid parameter over half of its last digit gives corner bounds of 0.868855–0.869289 pu. Inputs to the separate 1.2406 statement remain unknown. This certificate does not determine whether the actual Newton iteration converges above its bound.

## Rerun

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script regenerates the figure, parameter sweep and numerical comparisons.

![The sufficient-condition expression over load and its power bound over impedance norm and flat-start mismatch.](figures/result.png)

[Report](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPWRS.2018.2820430)
