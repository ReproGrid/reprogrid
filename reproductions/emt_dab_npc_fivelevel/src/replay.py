"""Compute current from the independently measured voltage timing and plateau heights."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
SOURCE={"22a":(9.4,.7),"22b":(27.,.7),"24SPS":(28.4,1.2),"24MCS":(16.4,1.2),"25SPS":(18.8,1.2),"25MCS":(17.6,1.2)}
L=100e-6
T=100e-6


def voltage(row,actual):
    v=np.zeros(1000)
    for left,right,level in row["intervals"]:
        v[round(left*10):round(right*10)]=row["measured_plateau_V"][str(level)] if actual else level
    return v


def integrate(primary,secondary):
    delta=primary-secondary/2
    # Pixel and DC-probe offsets cannot sustain a dc flux ramp in periodic operation.
    boundary=np.r_[0,np.cumsum(delta-delta.mean())]*T/(len(delta)*L)
    return boundary-np.mean((boundary[:-1]+boundary[1:])/2)


def run(out):
    data=json.loads((ROOT/"results/bridge_dwell.json").read_text())
    rows=[];trace={}
    for case,d in data.items():
        reference,tolerance=SOURCE[case]
        result={"panel":case,"reported_peak_A":reference,"frozen_atol_A":tolerance}
        for actual,key in [(False,"nominal_plateaus"),(True,"scope_plateaus")]:
            vp=voltage(d["primary"],actual);vs=voltage(d["secondary"],actual)
            current=integrate(vp,vs)
            pk=float(max(abs(current)))
            result[key]={"peak_A":pk,"minus_source_A":pk-reference,"within_frozen_tolerance":abs(pk-reference)<=tolerance,
                         "removed_mean_differential_voltage_V":float((vp-vs/2).mean())}
            if actual:
                trace[case]=(vp,vs,current)
                # Independently displace the two bridges against one another by half a scope pixel.
                pixels_per_cycle=226 if case.startswith("22") else 113
                nsteps=round(1000/(2*pixels_per_cycle))
                result["relative_timing_half_pixel_peak_range_A"]=[float(pk2) for pk2 in
                    sorted(max(abs(integrate(vp,np.roll(vs,s)))) for s in (-nsteps,0,nsteps))[::2]]
        rows.append(result)
    results=out/"results";results.mkdir(exist_ok=True,parents=True)
    (results/"peak_comparisons.json").write_text(json.dumps(rows,indent=2)+"\n")
    fig,axes=plt.subplots(2,2,figsize=(10,6),layout="constrained")
    fig.suptitle("Reconstructing DAB current from the measured bridge voltages",size=16,weight="bold")
    time=np.linspace(0,100,1001)
    for (a,b),case in zip(axes.T,("22a","22b")):
        vp,vs,cur=trace[case]
        a.step(time[:-1],vp,where="post",color="#087d86",lw=1.8,label="Primary")
        a.step(time[:-1],vs/2,where="post",color="#af6332",lw=1.5,label="Secondary / 2")
        a.set(title=f"Figure {case}  ·  reconstructed voltage levels",ylabel="Voltage (V)")
        a.legend(loc="lower right",fontsize=7)
        d=data[case];nom=integrate(voltage(d["primary"],False),voltage(d["secondary"],False))
        b.plot(time,nom,color="#7d7190",lw=1.8,label="Rated voltage levels")
        b.plot(time,cur,color="#087d86",lw=2,label="Scope voltage levels")
        b.axhline(SOURCE[case][0],color="#af6332",ls=":",label="Reported peak")
        b.set(xlabel="Time within a switching cycle (µs)",ylabel="Inductor current (A)")
        b.legend(fontsize=7,loc="lower left")
    for a in axes.flat:
        a.set_xlim(0,100);a.grid(alpha=.16);a.spines[["top","right"]].set_visible(False)
    figs=out/"figures";figs.mkdir(exist_ok=True,parents=True)
    fig.savefig(figs/"voltage_reconstruction.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
