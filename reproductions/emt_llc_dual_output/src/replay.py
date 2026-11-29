"""Recompute the four LLC operating points from independent scope-edge and circuit data."""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
VOLTAGE = [100., 230., 300., 417.]
POWER = [105., 242., 786., 1100.]
L_R, L_M, C_R, RATIO, VIN = 62e-6, 382e-6, 32e-9, 2., 390.


def equivalent(mode, frequency, harmonic_count=151):
    """FHA load reflection and exact square-wave harmonic currents for that linear load."""
    resistance = 8*RATIO**2*(VOLTAGE[mode-1]**2/POWER[mode-1])/np.pi**2
    drives = {1:[.5], 2:[.5,.5], 3:[1.,.5], 4:[1.,1.]}[mode]
    frequency = np.atleast_1d(frequency)
    h = np.arange(1, 2*harmonic_count, 2)[None,:]
    s = 2j*np.pi*frequency[:,None]*h
    dc_voltage = np.zeros(len(frequency))
    currents = []
    for drive in drives:
        factor = 2 if mode == 1 else 1
        load = resistance*drive/sum(drives)
        parallel = 1/(1/(s*L_M*factor)+1/load)
        impedance = s*L_R*factor+factor/(s*C_R)+parallel
        dc_voltage += VIN*drive/RATIO*np.abs(parallel[:,0]/impedance[:,0])
        harmonic_current = 4*VIN*drive/(np.pi*h*impedance)
        currents.append(np.sqrt(np.sum(abs(harmonic_current)**2,axis=1)/2))
    return dc_voltage, currents[0]/currents[-1]


def run(output):
    readings = json.loads((ROOT/"results/scope_readings.json").read_text())
    div_us = [2.,4.,2.,2.]
    width_px = [1762,1762,1762,1764]
    rows = []
    for i, edges in enumerate(readings["edge_centers_px"]):
        periods = (np.array(edges[2:])-edges[:-2])*(10*div_us[i]/width_px[i])
        freq = 1e3/np.mean(periods)
        predicted, ratio = equivalent(i+1, freq*1e3)
        fine_prediction, fine_ratio = equivalent(i+1, freq*1e3, 301)
        assert np.max(np.abs(fine_prediction-predicted)) < 1e-10
        assert np.max(np.abs(fine_ratio-ratio)) < 1e-6
        rows.append({"mode":i+1, "source":f"Fig. {i+6}, printed scope scales",
                     "source_output_V":VOLTAGE[i], "source_output_W":POWER[i],
                     "time_us_per_division":div_us[i], "ten_division_width_px":width_px[i],
                     "periods_us":periods.tolist(), "scope_frequency_kHz":float(freq),
                     "model_output_V":float(predicted[0]), "error_V":float(predicted[0]-VOLTAGE[i]),
                     "scope_frequency_model_current_ratio":float(ratio[0])})
    measured = np.divide(*readings["current_ac_rms_px_two_cycles"])
    original_fr = 1/(2*np.pi*np.sqrt(L_R*C_R))/1e3
    summary = {"mode_points":rows,"mode3_scope_AC_RMS_ratios":measured.tolist(),
               "mode3_earlier_visual_estimate":2.0,"mode3_earlier_absolute_tolerance":.25,
               "mode3_100kHz_model_ratio":float(equivalent(3,100e3)[1][0]),
               "printed_nominal_resonance_kHz":100.,"nominal_from_components_kHz":original_fr,
               "frozen_absolute_resonance_tolerance_kHz":3.0,
               "resonance_within_frozen_tolerance":bool(abs(original_fr-100.)<=3)}
    results = output/"results"
    results.mkdir(exist_ok=True, parents=True)
    (results/"operating_points.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    f = np.linspace(50e3,150e3,501)
    colors = ["#087e89","#bb5a2c","#5c659a","#567c31"]
    fig, axes = plt.subplots(2,2,figsize=(9.4,6),layout="constrained")
    fig.suptitle("Four measured switching frequencies in the dual-tank LLC", fontsize=16, weight="bold")
    for ax, row, color in zip(axes.flat, rows, colors):
        mode = row["mode"]
        sweep, _ = equivalent(mode,f)
        ax.plot(f/1e3,sweep,color=color,lw=2.1,label="FHA tank response")
        ax.axvline(row["scope_frequency_kHz"],color="#74828a",ls=":",lw=1)
        ax.scatter(row["scope_frequency_kHz"],row["source_output_V"],s=48,marker="D",color="#24383d",label="Published operating point",zorder=4)
        ax.scatter(row["scope_frequency_kHz"],row["model_output_V"],s=45,facecolors="white",edgecolors=color,linewidths=1.7,zorder=5,label="Model at scope frequency")
        ax.set(title=f"Mode {mode}   ·   {row['scope_frequency_kHz']:.1f} kHz   ·   {POWER[mode-1]:g} W",
               xlabel="Switching frequency (kHz)",ylabel="Output voltage (V)",xlim=(50,150))
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(alpha=.16)
    axes[0,0].legend(fontsize=7,frameon=False)
    figures=output/"figures"; figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"operating_points.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
