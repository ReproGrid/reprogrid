"""Recompute conductance extrema over the instrument span and the frozen wide scan."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parents[1]
SCAN = np.arange(500., 110001., 10.)
COLORS = ["#146d83", "#c45c34", "#7351a9", "#43825b"]
INK = "#21364a"
SUB = "#52687b"


def conductance(frequency, inductance_mH, control, digital=False):
    s = 2j * np.pi * np.asarray(frequency)
    switch_rate = 20000.
    update_rate = switch_rate * (16 if control == "MS-PWM" else 2)
    delay = 1.5 / update_rate
    crossover = 0.2 * 2 * np.pi * switch_rate
    inductance = inductance_mH * 1e-3
    proportional = crossover * inductance
    resonant = crossover * proportional / 10
    feedback = proportional + resonant * s / (s*s + (2*np.pi*50)**2)
    drive = np.exp(-s * delay)
    derivative_gain = 4 * delay**2 * crossover / np.pi**2
    if control == "D-AD" and not digital:
        damping = derivative_gain * s
    elif control in ("D-AD", "DD-AD"):
        deriv_rate = switch_rate * (16 if control == "D-AD" else 2)
        damping = -derivative_gain * deriv_rate * np.expm1(-s/deriv_rate)
    else:
        damping = 0.
    return 100 * np.real((1-damping*drive)/(s*inductance+feedback*drive)) / (3000/230**2)


def minimum(L, control, lower, upper, digital=False):
    freq = SCAN[(SCAN>=lower)&(SCAN<=upper)]
    sampled = conductance(freq, L, control, digital)
    candidates = [(float(sampled[0]), float(freq[0])), (float(sampled[-1]), float(freq[-1]))]
    for i in find_peaks(-sampled)[0]:
        opt = minimize_scalar(lambda x: conductance(x, L, control, digital),
                              bounds=(freq[i-1],freq[i+1]), method="bounded")
        candidates.append((float(opt.fun), float(opt.x)))
    g, f = min(candidates)
    return [f/1000, g]


def row_ok(v, ref, tol):
    return [abs(v[i]-ref[i])<=tol[i] for i in range(2)]


def draw(data, rows, out):
    fig = plt.figure(figsize=(11.4,6.2), layout="constrained", facecolor="#faf9f5")
    grid = fig.add_gridspec(2, 2, height_ratios=[.12,1], width_ratios=[1.25,1])
    title = fig.add_subplot(grid[0,:]); title.axis("off")
    title.text(0,.8,"Where does the conductance minimum occur?", fontsize=20, color=INK, weight="bold")
    title.text(0,.04,"Grid-following converter   /   1.5 mH filter   /   20 kHz switching   /   0.5 duty", fontsize=10,color=SUB)
    ax, ext = fig.add_subplot(grid[1,0]), fig.add_subplot(grid[1,1])
    for a in [ax,ext]:
        a.set_facecolor("#faf9f5"); a.spines[["top","right"]].set_visible(False)
        a.set_xlabel("Frequency (kHz)"); a.grid(axis="y",color="#dce2e3",lw=.8)
        a.axhline(0,color="#80909b",lw=.85)
    ax.set_title("Inside the experiment’s 5–41 kHz span", loc="left",pad=14,weight="bold",color=INK,fontsize=12)
    for c, color, row in zip(data["control_order"],COLORS,rows[:4]):
        f = np.linspace(5000.,41000.,1801)
        ax.plot(f/1000,conductance(f,1.5,c),color=color,lw=2,label=c)
        x,y=row["published_experimental_minimum"]; ax.scatter(x,y,s=48,color=color,edgecolor="white",lw=.8,zorder=4)
    ax.set_xlim(5,41);ax.set_ylim(-20,24);ax.set_ylabel("Relative conductance (% of nominal admittance)")
    ax.legend(ncol=2,frameon=False,loc="upper right",fontsize=9)
    ax.text(.03,.025,"Dots mark the reported experimental minima.",fontsize=9,transform=ax.transAxes,color=SUB)
    ext.set_title("Higher-frequency minima of D-AD",loc="left",pad=14,weight="bold",color=INK,fontsize=12)
    ext.axvspan(5,41,color="#dde7e7",alpha=.7,label="Measurement span")
    f=SCAN
    for digital,color,label in [(False,COLORS[1],"Analytic derivative"),(True,"#3c6878","320 kHz backward difference")]:
        g=conductance(f,1.5,"D-AD",digital)
        ext.plot(f/1000,g,color=color,label=label,lw=1.65)
    for label, xy,offset in [("27.92 kHz", rows[1]["instrument_band_model"],(0,12)),("106.98 kHz",rows[1]["wide_model"],(-23,12))]:
        ext.scatter(*xy,s=42,edgecolor="white",color=COLORS[1],zorder=3)
        ext.annotate(label,xy,xytext=offset,textcoords="offset points",ha="center",fontsize=9,color=INK,
                     bbox=dict(fc="#faf9f5",ec="none",pad=.5,alpha=.85))
    ext.set_xlim(0,111);ext.set_ylim(-22,36);ext.legend(frameon=False,fontsize=8.5,loc="upper right")
    fig.savefig(out,dpi=160,metadata={"Software":"ReproGrid"});plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,default=ROOT)
    out=parser.parse_args().out
    for name in ("results","figures"): (out/name).mkdir(parents=True,exist_ok=True)
    d=json.loads((ROOT/"results/table_ii.json").read_text())
    rows=[]
    for L, datum in d["by_inductance_mH"].items():
        for i,c in enumerate(d["control_order"]):
            band = minimum(float(L), c,5000,41000); wide=minimum(float(L),c,500,110000)
            ref=datum["analytic"][i];tol=datum["tolerances_kHz_and_percentage_points"]
            rows.append({"L_mH":float(L),"control":c,"published_analytic_minimum":ref,
                         "published_experimental_minimum":datum["experimental"][i],"frozen_tolerances":tol,
                         "wide_model":wide,"wide_against_analytic":row_ok(wide,ref,tol),
                         "instrument_band_model":band,"band_against_analytic":row_ok(band,ref,tol),
                         "digital_dad_model_in_band":minimum(float(L),c,5000,41000,True) if c=="D-AD" else None})
    assert len(rows)==8 and sum(sum(r["wide_against_analytic"]) for r in rows)==14
    assert all(all(r["band_against_analytic"]) for r in rows if r["control"]!="MS-PWM")
    assert all(all(r["wide_against_analytic"]) for r in rows if r["control"]=="MS-PWM")
    (out/"results/minima.json").write_text(json.dumps(rows,indent=2)+"\n")
    draw(d,rows,out/"figures/conductance.png")

if __name__=="__main__":main()
