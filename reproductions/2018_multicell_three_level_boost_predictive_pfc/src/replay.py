"""Estimate low-order grid-current harmonics at the single-module PFC test point."""
from math import cos, floor, pi, sin, sqrt
import numpy as np
from output import canvas, save

F_LINE, F_SWITCH = 60.0, 10000.0
PAPER_THD, TOLERANCE = 1.97, 0.45


def simulate(modules, ac_voltage, bus_voltage, power, update, delay_us=0.0):
    legs = 2 * modules
    dt = 1 / (legs * F_SWITCH)
    bus_cap = 180e-6 / legs
    load = bus_voltage**2 / power
    omega = 2 * pi * F_LINE
    input_peak = sqrt(2) * ac_voltage
    reference_peak = sqrt(2) * power / ac_voltage
    energy = .5 * bus_cap * bus_voltage**2
    current, previous_duty = 0., 1.
    samples = []
    count = round(.2 / dt)
    for k in range(count):
        t = k * dt
        voltage = sqrt(2 * energy / bus_cap)
        line = input_peak * sin(omega*t)
        samples.append((t, current if line >= 0 else -current, voltage))
        reference = reference_peak * abs(sin(omega * (t + dt)))
        requested = min(1., max(0., 1 - abs(line)/voltage + .0006*(reference-current)/(dt*voltage)))
        near_edge = min(requested, 1-requested)/(2*F_SWITCH) < delay_us*1e-6
        duty = requested
        if update == "one_update_late":
            duty = previous_duty
        elif update == "half_updated" or (update == "edge_window" and near_edge):
            duty = (previous_duty+requested)/2
        previous_duty = requested
        inductance = .0008 - .00006 * min((current/(18*sqrt(2)))**2, 1.)
        region = min(legs-1, floor(legs*(1-duty)))
        low_fraction = min(1., max(0., legs*duty - (legs-1-region)))
        high, low = voltage*(region+1)/legs, voltage*region/legs
        dwell = (high, dt*(1-low_fraction)/2), (low, dt*low_fraction), (high, dt*(1-low_fraction)/2)
        stored = 0.
        for level, width in dwell:
            if width <= 1e-15:
                continue
            mid_angle = omega*(t+width/2)
            half_advance = omega*width/2
            line_mean = input_peak * abs(sin(mid_angle)) * sin(half_advance)/half_advance
            change = (line_mean-level)*width/inductance
            end_current = max(0., current+change)
            conducting = width if current+change >= 0 else width*current/(-change)
            stored += level * (current+end_current)/2 * conducting
            current = end_current
            t += width
        energy += stored - voltage**2/load * dt
    rows = np.asarray(samples[-round(3/(F_LINE*dt)):])
    amplitude = 2/len(rows)*abs(np.fft.rfft(rows[:, 1]))[3:3*41:3]
    # Explicit projection at all integer harmonics checks FFT-bin selection.
    phase = 2*pi*F_LINE*rows[:, 0]
    orders = np.arange(1, 41)
    direct = 2/len(rows)*abs(np.exp(-1j*orders[:,None]*phase)@rows[:,1])
    if not np.allclose(amplitude, direct, atol=2e-12):
        raise ArithmeticError("Three-period FFT and harmonic projections disagree.")
    spectrum = amplitude/amplitude[0]*100
    return rows, spectrum, float(np.linalg.norm(spectrum[1:]))


def main():
    modes = [
        ("Immediate", "immediate", 0), ("1 µs edge window", "edge_window", 1),
        ("3 µs edge window", "edge_window", 3), ("Half updated", "half_updated", 0),
        ("One update late", "one_update_late", 0),
    ]
    legacy = simulate(3, 2400, 4800, 15000, "immediate")[2]
    runs = {label: simulate(1,500,1100,7850,mode,delay) for label,mode,delay in modes}
    fig,(wave,spectrum_axes) = canvas("Grid-current harmonics at the single-module PFC test point")
    colors = ["#273c59", "#397786", "#d47420", "#90658b", "#4254a2"]
    trace, _, _ = runs["3 µs edge window"]
    t = (trace[:,0]-.15)*1000
    sel = t <= 1000/F_LINE
    wave.plot(t[sel], trace[sel,1], color=colors[2], linewidth=2.2, label="Simulated input current")
    wave.plot(t[sel], sqrt(2)*7850/500*np.sin(2*pi*F_LINE*t[sel]/1000),
              color=colors[0], linestyle="--", linewidth=1., label="Sinusoidal reference")
    wave.set(xlabel="Time in cycle (ms)", ylabel="Input current (A)", title="500 V RMS  ·  7.85 kW  ·  60 Hz")
    wave.legend(loc="upper right", fontsize=8)
    p=wave.inset_axes([.12,.04,.37,.29])
    p.plot(t[sel],trace[sel,1],color=colors[2],lw=1.7)
    p.plot(t[sel],sqrt(2)*7850/500*np.sin(2*pi*F_LINE*t[sel]/1000),color=colors[0],ls="--",lw=1)
    p.set(xlim=(8.12,8.65),ylim=(-2.7,2),title="Zero crossing")
    p.tick_params(labelsize=7);p.title.set_fontsize(8)
    for j,label in enumerate(["3 µs edge window","One update late"]):
        amps=runs[label][1][1:24]
        spectrum_axes.bar(np.arange(2,25)+(j-.5)*.36,amps,.36,color=colors[2 if j==0 else 4],label=label)
    spectrum_axes.set(xlabel="Harmonic order", ylabel="Magnitude (% of fundamental)",title="Current spectrum under two update timings",xticks=[2,5,10,15,20,24])
    spectrum_axes.legend(fontsize=8)
    comparison=[{"timing":label,"computed_THD_pct":runs[label][2],
                 "inside_numeric_band":abs(runs[label][2]-PAPER_THD)<=TOLERANCE} for label,_,_ in modes]
    results={"reference":"Fig. 15 and Section VII; semiconductor and magnetic hardware are described in Table II.",
             "paper_point":{"modules":1,"legs":2,"input_V_RMS":500,"DC_link_total_V":1100,
                            "load_W":7850,"fundamental_Hz":60,"switching_Hz":10000,
                            "controller_inductance_H":.0006,"reported_computation_us":3},
             "frozen_gate":{"metric":"single-module grid-current THD","paper_pct":PAPER_THD,
                            "absolute_tolerance_percentage_points":TOLERANCE},
             "archived_mismatched_point":{"modules":3,"legs":6,"input_V_RMS":2400,"DC_link_total_V":4800,"load_W":15000,
                                          "computed_THD_pct":legacy},
             "matched_point_timing_tests":comparison,
             "source_graph_check":{"method":"Quadrature sum of approximate displayed bar heights for orders 2 through 33 in Fig. 15(b), excluding fundamental and DC.",
                                   "approximate_percent":1.94,"classification":"Source spectrum cross-check; excluded from model validation."},
             "resolved":False}
    table=[[label,i+1,(i+1)*F_LINE,float(amp)] for label,_,_ in modes for i,amp in enumerate(runs[label][1])]
    save(fig,results,["timing","harmonic_order","frequency_Hz","amplitude_pct_of_fundamental"],table)


if __name__ == "__main__":
    main()
