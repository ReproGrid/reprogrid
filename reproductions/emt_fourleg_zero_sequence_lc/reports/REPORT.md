# Can a single capacitance explain all three reported values?

Table III specifies 700 µH per phase, a 1.1 mH neutral inductor and 11 µF per phase. With the breaker open, Fig. 7(a) reduces the three branches to 1.3333 mH in series with 33 µF. Section III-B specifies 50 Hz and a 3 A **peak** neutral current. The two quoted voltages are a theoretical operating example. The 758 Hz source value is marked in Fig. 9. The comparison uses lossless branches. A positive series resistance would increase the port-voltage magnitude at fixed RLC parameters. [Paper, pp. 6–7, Fig. 7(a), Eq. (14), Fig. 9 and Table III](https://doi.org/10.1109/TIE.2024.3374399)

| Quantity | Paper | Model at listed values | Frozen tolerance | Allowed per-phase capacitance with other values held |
|---|---:|---:|---:|---:|
| Resonance | 758 Hz | 758.741 Hz | ±1.5 Hz | 10.97804–11.06528 µF |
| Port peak at 50 Hz | 285 V | 288.116 V | ±1.5 V | 11.06177–11.17831 µF |
| Capacitor peak at 50 Hz | 286 V | 289.373 V | ±1.5 V | 11.07165–11.18840 µF |

The two voltage constraints overlap. The lower capacitance limit from the capacitor voltage exceeds the upper limit from resonance by 6.37 nF. Holding the stated current and inductors fixed, **no individual capacitance value meets all three original tolerance bands**.

Two conditional alternatives illustrate what the three numbers can identify. At the nominal component values the two voltage bands share a peak current interval of 2.952–2.981 A. Alternatively, using the stated current and imposing 758 Hz and 286 V exactly gives 11.12972 µF per phase and a total inductance of 1.32037 mH. This pair also predicts a port peak of 284.756 V. The latter values are inferred, and the approximately 0.97% shift in equivalent inductance has several possible physical realizations. Rounded nominal component values and the peak current used in the theoretical example are the independent quantities required to resolve the difference.

The map colors the largest of the three absolute errors after division by its original tolerance. The white boundary encloses combinations that pass all three checks. This result covers the isolated zero-sequence example. Full converter power allocation and hardware dynamics require further evidence. [Numerical result](../results/joint_constraints.json) · [Joint parameter map](../figures/joint_constraints.png)
