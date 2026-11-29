# Direct comparison with the published SPWM hardware traces

Figures 8(b) and 10(b) show experimental DC-link ripple for five- and seven-phase inverters. Each contains four combinations of modulation index and load. For each grey experimental trace, we measured the largest within-switching-period peak-to-peak swing in the displayed 20 ms. The two darker curves in each panel denote the calculated envelope. Their coordinates are excluded from the measurement. [Original article, Figs. 8(b), 10(b), Tables VI–VII](https://doi.org/10.1109/TPEL.2019.2936429)

| Phases | Load label | m | Displayed Vpp | Ideal switches (Vpp) | 6 µs dead time, fine step (Vpp) | Fine model − display (V) |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 20° | 0.25 | 1.252 | 1.247 | 1.173 | −0.079 |
| 5 | 70° | 0.25 | 0.257 | 0.213 | 0.208 | −0.050 |
| 5 | 20° | 0.50 | 1.666 | 1.512 | 1.635 | −0.031 |
| 5 | 70° | 0.50 | ≥0.509* | 0.484 | 0.501 | ≤−0.008* |
| 7 | 20° | 0.25 | 1.584 | 1.635 | 1.548 | −0.037 |
| 7 | 70° | 0.25 | 0.337 | 0.246 | 0.242 | −0.096 |
| 7 | 20° | 0.50 | 1.530 | 1.715 | 1.732 | +0.201 |
| 7 | 70° | 0.50 | 0.495 | 0.436 | 0.457 | −0.038 |

*The five-phase, 70°, m = 0.5 trace touches its lower display limit. The plotted swing is a lower bound on the physical swing if acquisition extended beyond the axis limits. The report retains the displayed value and flags this condition.

**Circuit and numerical conventions.** The model has a floating star, 300 V supply, 5.3 Ω and 4.5 mH source impedance, 200 µF bus capacitance, 10 mΩ ESR and 2 kHz carrier. The 24 Ω phase resistance with 25 and 204 mH gives actual 50 Hz impedance angles of 18.12° and 69.47°, preserving the article’s 20° and 70° labels. The ideal-diode approximation clamps each leg according to outgoing current during the 6 µs blanking interval. Zero-current diode commutation, 25 nH capacitor ESL, IGBT drops and switching transients are outside this model.

For each switching configuration the state is propagated by a matrix exponential. Cases run for 100 ms. Only the last 20 ms contribute to the metric. The paper describes a 1 MHz low-pass filter and FFT removal of lower-frequency components. Its exact FFT bin selection and filter response are unavailable. For the reported model comparison we zeroed bins below 1 kHz and kept the model’s resolved band. Each JSON row also gives the unfiltered result. The ideal branch uses 1 µs time steps. For the blanked branch we compared 1 and 0.5 µs. The largest difference in the filtered model maximum across resolutions was 0.049 V. Peak timing on the published curves was checked by shifting the analysis windows over four carrier origins. Result files give all four offsets.

The eight hardware readouts are new descriptive comparisons. No experimental amplitude tolerance had been frozen. The earlier 0.3 V criterion covered a comparison between two numerical models with ideal gates. Keeping that distinction leaves the seven-phase, 20°, m = 0.5 discrepancy visible. These simulations and digitized hardware observations do not constitute a new hardware test. [Comparison rows](../results/ripple_comparison.json) · [Independent-model waveforms](../figures/dc_link_ripple.png)
