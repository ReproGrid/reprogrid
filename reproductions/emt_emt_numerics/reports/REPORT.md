# Does an electrically isolated circuit see switching events?

Figure 7 specifies a 0.9 mH inductor, 200 µF capacitor and 20 mΩ resistor in a series loop with 1 kV initial capacitor voltage and zero current. The undamped natural frequency is 375.1318 Hz, matching the figure’s 375.13 Hz label. The analytical damped frequency is 375.1276 Hz. The branch has no electrical connection to the half-bridge. It is integrated for 50 ms, with a shared or separate time grid. The exact reference is the exponentially damped sinusoidal current from the RLC initial-value problem. [Article, Fig. 7, Fig. 10 and Section V-B](https://doi.org/10.1109/TPWRD.2018.2797259)

For the half-bridge current, the original benchmark reports relative RMS error 0.0000860 at 100 µs. Independent TR-BDF2 with known gate event times gives 0.00008166 using the same base step, within the frozen absolute tolerance of 0.000040. This is an original numerical benchmark comparison. Its reference value is a simulation result.

The table below gives the newly computed relative RMS current errors of the *separate RLC branch* at 100 µs, each calculated against its analytical current at the observation points.

| Handling of half-bridge events | PWM 1.5 kHz | PWM 15 kHz |
|---|---:|---:|
| Independent uniform RLC grid, TR-BDF2 | 0.13050 | 0.13050 |
| Shared breakpoints, TR-BDF2 throughout | 0.11304 | 0.01457 |
| Shared breakpoints, one backward-Euler interval after every switch | 0.57405 | 0.71760 |

Sharing known breakpoints gives smaller smooth integration intervals at the higher switching frequency. Adding a backward-Euler interval after every event damps the independent oscillation, and the effect grows with the number of events. These error values are original ReproGrid sensitivity results. The study makes no claim to reproduce vendor software's internal switches or event detection. Known breakpoints remove the cost of searching for event times. Stage counts include two implicit solves for each TR-BDF2 interval and one for each backward-Euler interval.

The earlier separate workbench trapezoidal run had relative current error 0.5024 at a 100 µs step against the independent half-bridge reference, beyond its 0.037 numerical cross-check tolerance. Its 5 µs value was 0.02605. These workbench results concern the half-bridge circuit and a different integration rule. The new RLC analysis isolates one numerical mechanism. A backend-specific event trace is still needed to attribute the workbench difference. [Numerical comparisons](../results/rlc_errors.json) · [Step-size and switching-frequency plots](../figures/event_handling.png)
