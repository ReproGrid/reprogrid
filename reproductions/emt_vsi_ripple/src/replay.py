"""Evaluate the eight published SPWM hardware conditions with ideal and blanked switches."""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from studies_additional import vsi_time_trace

ROOT=Path(__file__).resolve().parents[1]
BASE={"voltage_V":300.,"dc_R_ohm":5.3,"dc_L_H":.0045,"dc_C_F":.0002,"cap_ESR_ohm":.01,
      "fundamental_Hz":50.,"pwm_Hz":2000.,"phase_R_ohm":24.,"time_end_s":.1}


def bandlimited_ripple(trace,dt):
    v=trace[-round(.02/dt):,1]
    spectrum=np.fft.rfft(v)
    spectrum[np.fft.rfftfreq(len(v),dt)<1000.]=0.
    return np.fft.irfft(spectrum,n=len(v))


def peak(ripple):
    return float(np.max(np.ptp(ripple.reshape(40,-1),axis=1)))


def run(out):
    rows=json.loads((ROOT/"results/hardware_readings.json").read_text())
    comparisons=[]
    traces={}
    for row in rows:
        n,m,angle=(row[k] for k in ("phases","m","load_angle_label_deg"))
        inductance={20:.025,70:.204}[angle]
        result=dict(row, RL_angle_deg=float(np.rad2deg(np.arctan(2*np.pi*50*inductance/24))))
        for label,dt,blank in [("ideal",1e-6,0.),("blanked",1e-6,6e-6),("fine",.5e-6,6e-6)]:
            p={**BASE,"integration_dt_s":dt,"m":m}
            trace,checks=vsi_time_trace(p,n,inductance,deadtime_s=blank)
            assert checks["max_phase_KCL_A"]<1e-8
            ripple=bandlimited_ripple(trace,dt)
            result[label+"_raw_peak_to_peak_V"]=checks["last_line_cycle_max_ripple_V"]
            result[label+"_bandlimited_peak_to_peak_V"]=peak(ripple)
            if label=="fine" and m==.5:
                traces[n,angle]=ripple
        result["fine_minus_displayed_hardware_V"]=result["fine_bandlimited_peak_to_peak_V"]-result["measured_max_period_ripple_V"]
        comparisons.append(result)
    results=out/"results";results.mkdir(exist_ok=True,parents=True)
    (results/"ripple_comparison.json").write_text(json.dumps(comparisons,indent=2)+"\n")
    fig,axes=plt.subplots(2,2,figsize=(10.5,6.1),layout="constrained")
    fig.suptitle("Switching ripple with 6 µs dead time at modulation 0.5",fontsize=16,weight="bold")
    for ax,((n,angle),v) in zip(axes.ravel(),traces.items()):
        color=("#107d82" if angle==20 else "#655f98")
        max_pp=peak(v)
        sample=next(r for r in comparisons if r["phases"]==n and r["load_angle_label_deg"]==angle and r["m"]==.5)
        txt=f"Model {max_pp:.3f} Vpp  ·  source {sample['measured_max_period_ripple_V']:.3f} Vpp"
        if sample["curve_touches_display_limit"]:
            txt+="*"
        ax.plot(np.arange(len(v))*.0005,v,color=color,lw=.65)
        ax.set(title=f"{n} phases    •    {angle}° load label",xlabel="Time within last grid cycle (ms)",ylabel="DC-link ripple (V)",xlim=(0,20))
        ax.text(.02,.91,txt,fontsize=8,transform=ax.transAxes,bbox={"boxstyle":"round,pad=.24","facecolor":"white","alpha":.94,"edgecolor":"none"})
        ax.grid(alpha=.18);ax.spines[["top","right"]].set_visible(False)
    fig.supxlabel("* One published trace touches the lower display boundary.",fontsize=8)
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"dc_link_ripple.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
