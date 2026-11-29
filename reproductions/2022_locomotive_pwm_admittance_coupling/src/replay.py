"""Traction feeder resonance, source labels and carrier mixing frequencies."""
import numpy as np
from scipy.optimize import minimize_scalar

from output import canvas, save

R, L = .1, .001
CAP = (200, 100, 60)
FIGURE = (355., 503., 650.)
TABLE = (432., 611., 789.)
COLORS = ("#107a77", "#436bb0", "#b85c37")


def admittance(frequency, capacitance):
    s = 2j * np.pi * frequency
    return 1 / (R + s * L) + s * capacitance


def switch_lines():
    # Sample a held, naturally compared, dual-edge carrier. Extract the
    # small-signal spectrum by symmetric modulation and exact edge integrals.
    fsw, fp, fundamental, duration = 1000, 420, 50, .2
    rate = 2 * fsw
    t = np.arange(round(duration * rate)) / rate
    direction = np.where(np.arange(len(t)) % 2 == 0, 1., -1.)
    frequencies = np.arange(100., 901., 5.)
    w = 2j * np.pi * frequencies[:, None]
    def gain(amplitude):
        duty_signal = .75*np.cos(2*np.pi*fundamental*t) + amplitude*np.cos(2*np.pi*fp*t)
        edges = t + (1 + direction * duty_signal)/(2*rate)
        return np.sum(direction*(np.exp(-w*t) - 2*np.exp(-w*edges) + np.exp(-w*(t+1/rate)))/w, axis=1)
    magnitude = np.abs(gain(.0001)-gain(-.0001)) / (.0001*duration)
    return sorted(frequencies[np.argsort(magnitude)[-3:]].tolist())


def main():
    figure,(left,right)=canvas("Traction feeder resonance across three capacitor banks")
    curve = np.linspace(200,900,1401)
    grid = []
    rows = []
    for color, micro, label, tab in zip(COLORS, CAP, FIGURE, TABLE):
        c=micro*1e-6
        natural = 1/(2*np.pi*np.sqrt(L*c))
        peak = float(minimize_scalar(lambda f: abs(admittance(f,c)),bounds=(.8*natural,1.2*natural),method="bounded").x)
        implied = 1e3/((2*np.pi*tab)**2*c)
        rows.append(dict(C_uF=micro, L_mH=1., R_ohm=R, fig15b_Hz=label, tableIII_Hz=tab,
                         ideal_LC_Hz=natural, lossy_min_admittance_Hz=peak,
                         frozen_tolerance_Hz=15., fig15b_within=bool(abs(natural-label)<=15.),
                         tableIII_within=bool(abs(natural-tab)<=15.), inferred_L_from_table_mH=implied))
        magnitude=20*np.log10(np.abs(admittance(curve,c)))
        grid.extend(zip([micro]*len(curve),curve,magnitude))
        left.plot(curve,magnitude,color=color,label=f"{micro} µF",lw=2)
        left.scatter(peak,20*np.log10(abs(admittance(peak,c))),color=color,s=35)
    cap_grid=np.linspace(52,218,400)*1e-6
    right.plot(cap_grid*1e6,1/(2*np.pi*np.sqrt(L*cap_grid)),c="#213954",label="Specified 1 mH",lw=2)
    right.scatter(CAP,FIGURE,color="#147e76",s=52,label="Fig. 15(b) legend",zorder=3)
    right.errorbar(CAP,TABLE,15,fmt="D",color="#ae5238",capsize=4,label="Table III ±15 Hz")
    left.set(title="Feeder admittance",xlabel="Frequency (Hz)",ylabel="Admittance magnitude (dB re 1 S)")
    right.set(title="Two sets of source frequencies",xlabel="Capacitance (µF)",ylabel="Resonance frequency (Hz)")
    for ax in (left,right): ax.legend(frameon=False)
    found=switch_lines()
    assert found==[420.,530.,630.] and all(r['fig15b_within'] and not r['tableIII_within'] for r in rows)
    save(figure,dict(conditions="Series R-L branch in parallel with a shunt capacitor; isolated feeder.",
                     resonance=rows, carrier_frequencies_Hz=dict(source=[420,530,630], recovered=found,
                     tolerance_Hz=2.,test_modulation_index=.75), reference="Fig. 15(b), Table III, accepted manuscript p. 8; PWM frequency example pp. 3–4."),
         ['C_uF','frequency_Hz','network_admittance_dB_re_1S'],grid)

if __name__ == "__main__":
    main()
