"""Separate the gate-to-completion interval and the middle drain-voltage transition."""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def run(out):
    data=json.loads((ROOT/"results/scope_readings.json").read_text())
    start,end=data["cursor_x_px"]
    scale=data["cursor_interval_ns"]/(end-start)
    times={q:(x-start)*scale for q,x in data["fractional_crossing_x_px"].items()}
    middle=times["0.9"]-times["0.1"]
    intervals=[times["0.1"],middle,data["cursor_interval_ns"]-times["0.9"]]
    assert np.isclose(sum(intervals),124.6)
    vdc,current,cap=600.,2.,150.
    model_full=2*cap*vdc/current/1000.
    model_middle=.8*model_full
    table_current=np.array([1.,2.,3.,4.,5.,7.,12.5])
    table_delay=np.array([193.,125.,103.,87.,73.,60.,60.])
    model_full_table=2*cap*vdc/table_current/1000.
    summary={"test":{"voltage_V":vdc,"load_A":current,"switching_kHz":50.,
                     "assumed_constant_capacitance_per_device_pF":cap},
             "Fig20_cursor_interval_ns":124.6,"Fig20_monitor_reading_ns":125.,
             "Fig20_scope_fractional_times_ns":times,"Fig20_segments_ns":intervals,
             "Fig20_model_pure_voltage_0_100_ns":model_full,"Fig20_model_pure_voltage_10_90_ns":model_middle,
             "Fig20_model_minus_monitor_ns":model_full-125.,
             "frozen_full_interval_tolerance_ns":20.,"full_interval_within_tolerance":bool(abs(model_full-125.)<=20.),
             "Fig20_10_to_90_duration_ns":middle,"model_minus_scope_10_to_90_ns":model_middle-middle,
             "effective_capacitance_each_middle_segment_pF":current*middle*1000/(2*.8*vdc),
             "effective_capacitance_each_whole_interval_pF_if_all_time_is_charging":current*124.6*1000/(2*vdc),
             "TableIV_programmed_delays_ns":table_delay.tolist(),"TableIV_load_A":table_current.tolist(),
             "simple_charge_times_ns_at_table_currents":model_full_table.tolist()}
    results=out/"results"; results.mkdir(exist_ok=True,parents=True)
    (results/"timing_windows.json").write_text(json.dumps(summary,indent=2)+"\n")
    fig, (ax,bx)=plt.subplots(1,2,figsize=(10.4,4.6),layout="constrained")
    fig.suptitle("SiC commutation timing at 600 V",fontsize=17,weight="bold")
    colors=["#777f88","#097983","#be7643"]
    left=0.
    for width,label,color in zip(intervals,["Cursor to 10%","10–90% voltage","90% to cursor"],colors):
        ax.barh(1,width,left=left,height=.34,color=color,label=label)
        ax.text(left+width/2,1.23,f"{width:.1f}",ha="center",fontsize=10); left+=width
    ax.barh(0,model_middle,left=0,height=.34,color=colors[1])
    ax.text(model_middle/2,.23,f"{model_middle:g}",ha="center",fontsize=10)
    ax.set(yticks=[0,1],yticklabels=["Linear model\n10–90%","Scope\nFig. 20"],ylim=(-.65,1.68),xlim=(0,130),xlabel="Elapsed time (ns)",title="Timing windows at 2 A")
    ax.legend(loc="lower center",fontsize=8,frameon=False)
    currents=np.linspace(.85,12.7,330);caps=np.linspace(90,260,250)
    field=2*caps[:,None]*vdc/currents[None,:]/1000
    fill=bx.contourf(currents,caps,field,np.linspace(0,300,25),cmap="viridis",extend="max")
    contour=bx.contour(currents,caps,field,[60,90,125,193],linewidths=1,colors="white")
    bx.clabel(contour,inline=True,fmt="%g ns",fontsize=8)
    bx.scatter(current,cap,s=70,color="white",edgecolors="black",marker="D",label="Held model")
    bx.legend(loc="upper right",fontsize=8)
    bx.set(xlabel="Load current (A)",ylabel="Effective capacitance per switch (pF)",title="Constant-current charging model")
    fig.colorbar(fill,ax=bx,pad=.01,label="0–100% time (ns)")
    ax.spines[["top","right"]].set_visible(False)
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"timing_windows.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
