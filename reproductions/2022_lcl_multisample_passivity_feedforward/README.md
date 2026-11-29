# Phase margins of a multisampled LCL current controller

The no-feedforward, PD and P cases give −5.484°, 24.890° and 27.040°. Fig. 16 reports −4.6°, 25.7° and 27.9°. All lie within the frozen ±2°. The LCL frequency of 2516.461 Hz also agrees with 2516 ± 2 Hz.

The previous comparison transcribed the PD label as 28.7°. Both the red Fig. 16 annotation and PDF vector text give 25.7°. The declared PR cutoff is 5 Hz, with a 1–10 Hz sensitivity sweep. Hardware sampling jitter and broadband measurements remain open.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Three three-phase return-ratio curves and sensitivity to the proportional–resonant controller cutoff. Diamonds are the Fig. 16 margin labels.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TPEL.2022.3187575)
