"""Solve one DAB period at the measured lag and test the series-wiring hypothesis."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from studies_ports import dab3_cycle

ROOT=Path(__file__).resolve().parents[1]


def run(out):
    p=json.loads((ROOT/"results/frozen_inputs.json").read_text())
    reads=json.loads((ROOT/"results/graph_readings.json").read_text())
    measured=reads[0]
    delay=float(np.median(measured["secondary_minus_primary_delay_us"]))
    power=measured["three_phase_primary_power_assuming_balanced_kW"]
    current=measured["Fig14_measured_phase_peak_absolute_A"]
    def solve(delay_us,per_side_uH):
        trace,_,_,row=dab3_cycle(p,delay_us*1e-6,per_side_uH*1e-6)
        assert row["periodic_closure"]<1e-8
        return trace,{"primary_kW":row["power_into_primary_W"]/1000,"secondary_kW":row["power_at_secondary_W"]/1000,
                      "peak_phase_A":row["phase_A_peak_A"]}
    inferred=brentq(lambda x:solve(delay,x)[1]["primary_kW"]-power,0.,8.,xtol=1e-9)
    peak_inverse=brentq(lambda x:solve(delay,x)[1]["peak_phase_A"]-current,0.,8.,xtol=1e-9)
    base_wave,base=solve(delay,0.)
    adjusted_wave,adjusted=solve(delay,inferred)
    summary={"original_conditions":{"Vdc":1200,"switching_kHz":20,"rating_kW":100},
             "original_2us_zero_added_leakage":solve(2.,0.)[1],
             "earlier_power_absolute_tolerance_kW":8,"earlier_peak_A_estimate":97,
             "earlier_current_absolute_tolerance_A":10,"phase_shift_five_edge_median_us":delay,
             "no_added_leakage_at_measured_shift":base,
             "conditional_wire_L_per_side_uH_from_primary_power":inferred,
             "held_out_current_residual_A_using_power_inverse":adjusted["peak_phase_A"]-current,
             "conditional_wire_L_per_side_uH_from_current":peak_inverse,
             "model_with_power_inferred_leakage":adjusted}
    results=out/"results";results.mkdir(exist_ok=True,parents=True)
    (results/"lag_and_leakage.json").write_text(json.dumps(summary,indent=2)+"\n")
    leaks=np.linspace(0,5,121)
    per_shift=[]
    shifts=np.ravel([min(measured["secondary_minus_primary_delay_us"]),delay,
                     max(measured["secondary_minus_primary_delay_us"])])
    for dt in shifts:
        per_shift.append([solve(dt,L)[1]["primary_kW"] for L in leaks])
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.1,4.7),layout="constrained")
    fig.suptitle("Three-phase DAB at the waveform-derived bridge lag",fontsize=16,weight="bold")
    ax.fill_between(leaks,per_shift[0],per_shift[2],color="#aed9d7",alpha=.8,label="Five-edge lag range")
    ax.plot(leaks,per_shift[1],color="#137780",lw=2,label="Model at median lag")
    ax.axhline(power,color="#343745",ls="--",label="Power inferred from Fig. 14")
    ax.scatter(inferred,power,color="#b76332",s=50,zorder=5,label="Power-matched leakage")
    ax.set(xlabel="Added leakage on each side (µH)",ylabel="Primary active power (kW)",title="Sensitivity to wiring inductance")
    ax.legend(loc="upper right",fontsize=8,frameon=False)
    for wave,label,color in [(base_wave,"Listed leakage only","#6e6d92"),(adjusted_wave,"Power-matched leakage","#137780")]:
        bx.plot(wave[:,0]*1e6,wave[:,7],color=color,lw=2,label=label)
    bx.axhline(current,ls=":",color="#af612f",label="Measured positive peak")
    bx.set(xlabel="Time (µs)",ylabel="Phase current (A)",title="Independent periodic current solutions")
    bx.legend(fontsize=8,loc="lower left",frameon=True)
    for a in (ax,bx):
        a.grid(alpha=.16);a.spines[["top","right"]].set_visible(False)
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"lag_and_leakage.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
