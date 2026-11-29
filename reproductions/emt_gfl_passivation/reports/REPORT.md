# Conductance minima under two frequency windows

Table I gives a 20 kHz carrier, 50 Hz grid frequency, 3 kVA and 230 V RMS. Section III-A specifies 23 discrete injection frequencies from 5 to 41 kHz with zero grid bias, mean duty 0.5 and current-loop relative bandwidth 0.2. The first three controls update twice per carrier and MS-PWM updates sixteen times. The continuous single-frequency model uses the delay and PR controller of Eqs. (2)–(4), the Norton input admittance of Eq. (6), and the gain from Eq. (8). The realized D-AD derivative uses a backward difference at 320 kHz. DD-AD uses a backward difference at 40 kHz. The analytical D-AD curve in Fig. 5 uses the continuous derivative.

| Filter | D-AD around the measurement span | Table II analytic | Table II experimental | 0.5–110 kHz model |
|---|---|---|---|---|
| 1.5 mH | −16.25% at 27.92 kHz | −16.2% at 27.9 kHz | −14.1% at 27 kHz | −16.80% at 106.98 kHz |
| 2.5 mH | −9.75% at 27.92 kHz | −9.7% at 27.9 kHz | −7.9% at 27 kHz | −10.08% at 106.98 kHz |

The experiment’s independent frequency span identifies the D-AD trough summarized in Table II. The preregistered wider search still misses the two analytic D-AD frequencies by 79.08 kHz. Its other 14 scalar comparisons pass their original tolerances of 2 kHz and 0.6 or 0.45 percentage points for the two inductances. For baseline, D-AD and DD-AD, all 12 in-band scalar comparisons pass. MS-PWM has an analytic minimum around 80.73 kHz outside the instrument span, which the paper explicitly notes. Within the measured span its model minimum is at the high-frequency boundary. Each comparison has its source, search window, and tolerance in the JSON files.

Implementing the 320 kHz backward difference moves the in-band trough to 26.79 kHz and changes its depth to −15.37% at 1.5 mH. This diagnoses sensitivity to the physical derivative implementation. Table II’s experimental numbers come from hardware. The model and the discrete sampling and sideband effects above the Nyquist frequency limit what can be inferred about them. The replay covers the admittance model and supplies no independent hardware or time-domain grid stability test.

[Source article](https://doi.org/10.1109/TPEL.2022.3181935)
