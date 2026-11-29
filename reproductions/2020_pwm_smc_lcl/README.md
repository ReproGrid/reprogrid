# Three-phase PWM-SMC inverter with an LCL filter

An independent switching and sampled-data model of the December 2020 IEEE TPEL paper. The study examines the filter resonance, the proportional-gain boundary and A-phase current tracking during a reference change. The public results contain simulated traces.

With Python 3.12 and the packages in requirements.txt, run from this directory.

```sh
python -m pip install -r requirements.txt
python src/replay.py --out replay-output
python src/plot.py --results replay-output --out replay-figures --lang en
```

For Chinese figure labels, use `--lang zh` with a supported CJK font. The result table, method and limits are in the [report](reports/REPORT.md). The parameter file retains the three comparison tolerances from the research protocol. [Paper](https://doi.org/10.1109/TPEL.2020.2990496)
