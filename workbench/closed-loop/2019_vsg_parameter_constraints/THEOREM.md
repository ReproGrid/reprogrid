# Can the two crossover constraints certify full VSG stability?

The paper studies a swing loop, converter voltage dynamics and a resonant grid line. At zero initial angle, equal internal and grid voltages and zero virtual impedance, the three factors in Eqs. (1)–(5) give the following feedback characteristic polynomial. Define X=ωL and B=1.5 E² X.

    (M s² + D s)(C ti s³ + C s² + Kp s + Ki)((R+Ls)² + X²) + B(Kp s + Ki)

The reduced gain H is B/(R²+X²). Its unique positive crossover solves u²(M²u²+D²)=H². The left-hand side is strictly increasing at positive u. Testing the sign of that expression at ω/10 and D/M therefore verifies both Eq. (8) bounds. The converter has stable poles and its magnitude stays above −3 dB through 100 Hz for the example. The rational certificate encloses 100π using Machin’s identity and alternating sums. Interval arithmetic keeps the full Routh first-column signs separate from zero.

At source M=2600 and source D=1591500, with zero virtual impedance, the reduced crossover is 2.00007 rad/s against 31.416 and 612.115 rad/s. The full characteristic has two unstable roots near 0.646 ± j313.329 rad/s. A separately derived model uses the swing angle and speed, the converter terminal angle and its first two derivatives, and the physical d/q grid currents. It recovers the characteristic directly from the seven-state Jacobian. Rational complex Taylor bounds certify one root in each of two 0.035 rad/s disks at a rational representation of nominal frequency. The native terminal experiment starts with zero pre-event power and measures the growing free oscillation after the input is removed. A smaller damping gain with the same M and line provides a decaying control case.

For published Case 3 the reduced closed-loop polynomial is M s² + D s + H. Positive M, D and H and its negative discriminant give exact real pole part −15915/5200 per second. The reduced transfer is asymptotically stable even though the Fig. 4 discussion calls it unstable. This statement concerns the reduced equation. Undisclosed controls, initialization and delays affect the original switching trajectory. The complete physical Case 3 Fig. 5 waveform has two failed source gates in the baseline. The ringdown and Eq. (8) counterexamples have separate conditions from all three Fig. 5 switched tests.

Run `python theorem_check.py` and `python line_jacobian.py` for the two independent standard-library calculations. Run `python analyze_release.py manuscript.pdf readback.csv` with NumPy and PyMuPDF to measure the printed curves in a supplied copy of the UCD manuscript.
