# Independent measurements from the full-load scope

Fig. 17 labels the operating condition 5 V to 3.3 V at 3.9 A. The on-screen measurements read **3.28 V mean output and 2.93 A mean inductor current**. At the 200 ns/div timebase the three complete periods span 495.75–500.00 ns. The fraction of each period spent at the lower switching-node voltage, corresponding to the long duty interval, is 71.95–72.19%. The current trace gives 1.112–1.131 A peak to peak using its 1 A/div marking. The paper describes the duty as approximately 70%. These reads refer to the electrical node transition, which can differ from a gate command during commutation. [Paper, Fig. 17 and Table III](https://doi.org/10.1109/TIE.2019.2897537)

| Case | Output mean (V) | Input mean (A) | Input ripple (App) |
|---|---:|---:|---:|
| Source operating-point readings | 3.280 | 2.930 | 1.112 median |
| Prior 70% duty, 0.846 Ω load | 3.451 | 3.142 | 1.333 |
| Scope duty 71.97%, same resistive load | 3.496 | 3.231 | 1.297 |
| Scope duty, 3.9 A constant-current load | 3.519 | 3.051 | 1.303 |
| Scope duty, constant current, R and L inferred from output voltage and current swing | 3.280 | 3.052 | 1.112 |

The model retains the published 278 nH, 0.141 Ω cable and 26.6/13.2 µF capacitors in the first three model cases. Switch resistances of 10/10/20 mΩ are assumptions, and dead time is omitted. The 70% resistive-load result misses the nominal 3.3 V by 0.15105 V, exceeding the original 0.150 V tolerance. Using the electrical-node duty directly increases the voltage discrepancy. Changing only the type of load likewise fails to explain the measured point.

With the duty and 3.9 A load held, fitting mean voltage and current ripple requires an effective series resistance of 0.2410 Ω and inductance of 303.8 nH. The unused current mean then remains 0.122 A high. These effective parameters absorb unmodeled losses and switching dynamics. They cannot identify the physical cable parameters by themselves. From periodic charge balance the measured duty and input-current mean suggest approximately 3.75 A output under the small-ripple approximation. The exact switched solution above provides the check without that approximation. Independent load-current traces, switch voltage drops, gate delays and cable temperature would help distinguish these explanations.

The model propagates the two circuit states using matrix exponentials and a periodic state condition. The optional source reader measures three complete cycles using the switch-node trace and the calibrated current channel. The displayed channel means were transcribed from the same figure. Parameter sweeps and both simulated waveforms are generated from these independent calculations. [Operating-point data](../results/operating_point.json) · [Sensitivity and current waveforms](../figures/operating_point.png)
