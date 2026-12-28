# Closed-loop workbench study

Two switched three-phase bridges feed separate LCL filters with their carriers 180° apart. With −3400 and −2700 Hz probes, the differential grid current peaks at −2650 and −3350 Hz on both grids. The conjugate coordinates in Eq. (4) give 2650 and 3350 Hz. The archived 0 Hz criterion requires exact agreement of these derived indices. The 0.2 s window resolves 5 Hz bins.

Two approximate frequencies discussed near Fig. 10(b) serve as probes. The published current regulator, capacitor feedforward and anti-aliasing filter lack full coefficients. The independent controller tests forced sidebands only. Eigenvalue crossings, spontaneous oscillation and bench behavior remain open.

两台三相开关桥各接 LCL 滤波器，载波相差 180°。以 −3400 和 −2700 Hz 注入微扰，两套步长均从网侧差动电流检出 −2650 和 −3350 Hz。按式 (4) 的共轭坐标换算，分别为 2650、3350 Hz，与归档推导的两个频率索引完全相符。相干窗为 0.2 s，频格间隔 5 Hz。原容差 0 Hz 仅指索引必须相同。

图 10(b) 附近的两个近似频率在这里用作探针。原电流调节器、电容电压前馈和抗混叠滤波器的系数未公开。独立控制环只能核对受迫边带，未验收闭环交越、自发振荡或台架结果。

## Which frequency is verified?

The archived tests use the approximate −3.4 and −2.7 kHz crossings discussed with Fig. 10(b) as exact injected probes. The reference indices follow from Eq. (4), the discussion of Fig. 3(c) and the negative-sequence transformation on PDF p. 4. These are derived targets. The paper does not provide two independent instrument readings at these exact frequencies. The archive assigns zero tolerance to the integer indices. Its registration date is unknown.

With f0 = 50 Hz and fc = 6000 Hz the conjugate branch uses fp + f0 + fc. A measured space vector defined as alpha + j beta rotates with the opposite sign at that line. We search the whole negative half of the control band, excluding DC and the Nyquist endpoint, without passing the expected frequency to the peak finder. The line in the differential grid current gives one estimate. The difference of bridge voltages reconstructed by differential KVL gives another after subtracting a matching no-probe run. Directly decimated switching voltages have substantial aliasing.

| Injected fp | Derived index | 3.4722 µs peak | 1.7361 µs peak | Refined differential magnitude | Independent switched solution |
|---|---:|---:|---:|---:|---:|
| −3400 Hz | 2650 Hz | −2650 Hz | −2650 Hz | 58.069 mA | 58.336 mA |
| −2700 Hz | 3350 Hz | −3350 Hz | −3350 Hz | 45.134 mA | 45.282 mA |

The first 80 ms are discarded. The next 200 ms use 28,800 recorded samples at 144 kHz on both grids. The 5 Hz bin spacing applies even though the line indices match exactly. Magnitudes, solver refinement and replay hashes are separate internal checks.

## Reconstruction and controls

Table I gives 600 V per DC source, 110 V RMS grid phase voltage, 50 Hz fundamental, 6 kHz carriers and 12 kHz sampling. Each LCL branch uses 1.5 mH, 5 µF, 1.5 mH. The grid inductance shared by both bridges is 1.5 mH. The controller reads the converter-side current and capacitor voltage. It rejects zero sequence, uses a stationary current gain of 3 ohms and feeds forward half the capacitor-voltage deviation from a known grid sinusoid. The current reference supplies the nominal capacitor current. These coefficients, the ideal angle reference and direct sampling are independent choices. A one-sample delay precedes double-update sinusoidal PWM. The balanced modulation probe has amplitude 0.01. Both bridges use ideal switches.

With the carriers aligned the differential response vanishes by symmetry. Moving the probes to −3390 and −2710 Hz shifts the indices to 2660 and 3340 Hz. Additional runs halve the probe or change damping. Only the two baseline frequency indices count. These forced responses do not test whether a disturbance grows without an injected probe.

Use Python with NumPy and SciPy. Run python3 analyze_release.py for the independent switched solution. This integrates common and differential LCL states between successive carrier extrema, applying each of the six switching edges at its continuous crossing time. It computes Fourier coefficients from the edge times and network transfer. Add --replay with PHIL configured below to rerun the circuits and regenerate [all comparisons](comparisons.json). See the [protocol](protocol.json) for the archived comparison conditions and source checksums.

[Paper](https://doi.org/10.1109/tpel.2017.2731313) · [Project index and tested scope](release.json) · [Result figure](native.png)

Open the editable .peproj.json files in PHIL. To check the sampled results in Node.js, set `REBUILDIEEE_EMT_STUDIO` to the directory of your installed workbench and run `node replay.cjs`. The per-project receipts record source metrics, assumptions and integration-grid checks.
