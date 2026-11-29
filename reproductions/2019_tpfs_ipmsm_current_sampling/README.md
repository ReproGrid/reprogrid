# Single-cycle current reconstruction in a four-switch drive

Using the same 4.14/5.00 A samples, a 540 V split bus, 4.2/10.1 mH and 66 electrical degrees, the independent winding model gives −5.20172, 4.61819 and 0.58354 A. All three lie inside ±0.02 A of the measured −5.20, 4.61 and 0.59 A.

Literal Table II slopes yield −5.23629 A on phase A, outside tolerance. Raw ADC samples over multiple periods, magnet flux and actual sampling skew are unavailable. This comparison covers the single period in Fig. 3.

## Run the analysis

From the unpacked directory, install the requirements and run the script.

```sh
python -m pip install -r requirements.txt
python src/replay.py
```

The script writes the numerical comparisons, parameter sweep and figure. The accompanying report documents source locations, operating conditions and open questions.

![Three phase currents over a 125 µs PWM period, the two nonsimultaneous sample times, and sensitivity to rotor angle and timing.](figures/result.png)

[Read the result](reports/REPORT.md) · [Source paper](https://doi.org/10.1109/TIE.2018.2838114)
