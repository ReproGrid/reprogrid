"""Predict both load-step responses using the clock inferred from only the slow current ramp."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
FS=20000.
C=380e-6
V1=300.
L=300e-6
STEP=.05
SETPOINT=300.


def current(duty):
    return V1/(FS*L)*duty*(1-2*duty)


def simulate(mu,clock):
    dt=1/FS
    n=(mu-1)//2
    offsets=np.arange(-n,n+1)*FS/clock
    v=SETPOINT
    d=(1-np.sqrt(1-8*(v/900)/(V1/(FS*L))))/4
    t=np.arange(round(.4*FS)+1)/FS
    voltage=np.empty_like(t)
    driver=np.empty_like(t)
    for i,s in enumerate(t):
        resistance=900. if s<STEP else 90.
        amps=current(d)
        voltage[i]=v
        driver[i]=amps
        candidates=np.clip(d+offsets,0,.25)
        projected=v+(amps+current(candidates)-2*v/resistance)/(FS*C)
        selected=candidates[np.argmin((projected-SETPOINT)**2)]
        v+=(resistance*amps-v)*(-np.expm1(-dt/(resistance*C)))
        d=selected
    return t,voltage,driver


def settling(t,v,percent):
    last=np.flatnonzero((t>=STEP)&(abs(v-SETPOINT)>percent*SETPOINT/100))[-1]
    return float((last+1-round(STEP*FS))*(1e3/FS))


def draw(data, runs, rows, out):
    fig,axs=plt.subplots(2,2,figsize=(10.8,6.2),layout="constrained",width_ratios=[1.7,1],
                         facecolor="#faf9f5")
    fig.suptitle("DAB load-step recovery",ha="left",x=.07,fontsize=20,weight="bold",color="#21364a")
    colors=["#136f80","#c15b31"]
    for i,(mu,color) in enumerate(zip((3,21),colors)):
        a,b=axs[i];t,v,current_a=runs[mu]
        for ax in [a,b]:
            ax.set_facecolor("#faf9f5");ax.spines[["top","right"]].set_visible(False);ax.grid(axis="y",lw=.6,color="#dde1de")
        a.set_xlim(-5,215 if mu==3 else 45);a.set_ylabel("DC output voltage (V)")
        a.axhspan(297,303,color="#cfe6de",label="±1% of 300 V");a.axvline(0,color="#819399",lw=1,ls=":")
        a.plot((t-STEP)*1000,v,color=color,lw=1.45,label="Independent averaged model")
        a.set_title(f"{mu} candidate shifts per period",loc="left",fontsize=12,weight="bold",color="#21364a")
        if i==0:a.legend(frameon=False,fontsize=8,loc="lower right")
        rows_mu=[r for r in rows if r["mu"]==mu]
        pubs=data["panels"][str(mu)]["voltage_band_settling"]
        positions=np.array([0,1,2])
        band_names=["0.5","1","2"]
        obs=[pubs[k]["central_ms"] for k in band_names]
        lo=np.array([pubs[k]["vertical_2px_bounds_ms"][0] for k in band_names])
        hi=np.array([pubs[k]["vertical_2px_bounds_ms"][1] for k in band_names])
        b.plot(positions,[r["predicted_ms"] for r in rows_mu],label="Independent model",color=color,
               ls="none",marker="D",markersize=6,zorder=3)
        b.errorbar(positions+.1,obs,yerr=[obs-lo,hi-obs],fmt="o",color="#243e4b",capsize=3,label="Figure centreline ±2 px",ms=5)
        b.axhline(data["arrow_ms"][str(mu)],color="#677b85",ls="--",lw=1,label="Published duration arrow")
        b.set_xticks(positions,["0.5%","1%","2%"])
        b.set_xlim(-.38,2.5);b.set_ylim(0,225 if mu==3 else 44)
        b.set_title("Time to remain within each band",loc="left",fontsize=11,weight="bold",color="#21364a")
        b.set_ylabel("Time after load step (ms)")
        if i==1:
            b.legend(frameon=False,fontsize=7.4,loc="upper right",bbox_to_anchor=(1.04,.85))
            a.set_xlabel("Time after the 900 to 90 Ω step (ms)");b.set_xlabel("Voltage band around 300 V")
    fig.savefig(out,dpi=160,metadata={"Software":"ReproGrid"});plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,default=ROOT);out=parser.parse_args().out
    for name in ("figures","results"):(out/name).mkdir(parents=True,exist_ok=True)
    data=json.loads((ROOT/"results/figure8_features.json").read_text())
    fits=data["panels"]["3"]["ramp_fits"]
    clocks=[FS**2/f["duty_slope_per_s"] for f in fits]
    runs={mu:simulate(mu,clocks[0]) for mu in (3,21)}
    summaries=[];rows=[]
    for mu in (3,21):
        key=str(mu)
        t,v,_=runs[mu]
        tol=data["frozen_absolute_tolerance_ms"][key]
        for band in (.5,1,2):
            value=settling(t,v,band);reference=data["panels"][key]["voltage_band_settling"][str(band)]
            rows.append({"mu":mu,"band_percent":band,"predicted_ms":value,**reference})
        locked=settling(t,v,1)
        ref=data["panels"][key]["voltage_band_settling"]["1"]["central_ms"]
        arrow=data["arrow_ms"][key]
        t0,v0,_=simulate(mu,150e6)
        base=settling(t0,v0,1)
        summaries.append({"mu":mu,"frozen_tolerance_ms":tol,"reported_arrow_ms":arrow,
                          "old_150MHz_ms":base,"old_test_against_arrow":abs(base-arrow)<=tol,
                          "inferred_clock_ms":locked,"inferred_clock_against_arrow":abs(locked-arrow)<=tol,
                          "figure_centreline_1percent_ms":ref,"same_band_error_ms":locked-ref,
                          "same_band_within_frozen_time_tolerance":abs(locked-ref)<=tol})
    result={"clock_primary_and_two_subwindows_MHz":[c/1e6 for c in clocks],
            "charge_balance_uF":[f["charge_slope_uF"] for f in fits],"model_C_uF":C*1e6,
            "source_comparisons":summaries,"band_sensitivity":rows}
    assert all(r["same_band_within_frozen_time_tolerance"] for r in summaries)
    assert [r["old_test_against_arrow"] for r in summaries]==[False,True]
    (out/"results/recovery.json").write_text(json.dumps(result,indent=2)+"\n")
    draw(data,runs,rows,out/"figures/recovery.png")


if __name__=="__main__":main()
