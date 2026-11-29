"""Reproduce the PWM benchmark and quantify event-induced numerical damping in its isolated RLC."""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model_library.emt_integration import linear_step
from studies_circuits import halfbridge_trial

ROOT=Path(__file__).resolve().parents[1]
L,C,R,V0=.9e-3,200e-6,.02,1000.
STOP=.05
A=np.array([[-R/L,1/L],[-1/C,0.]])
ALPHA=R/(2*L)
OMEGA=np.sqrt(1/(L*C)-ALPHA**2)


def test_rlc(base_intervals,carrier,rule):
    # Rounded picosecond timestamps collapse only floating-point duplicates.
    observation=np.rint(np.linspace(0,STOP,base_intervals+1)*1e12).astype(np.int64)
    starts=np.arange(round(STOP*carrier))/carrier
    events=np.rint((starts[:,None]+np.array([0.,.4/carrier])).ravel()*1e12).astype(np.int64)
    active=events[(events>0)&(events<observation[-1])]
    timeline=observation if rule=="independent" else np.union1d(observation,active)
    event_set=set(active.tolist())
    states=np.empty((len(timeline),2));states[0]=[0,V0]
    cache={};ns=0
    for j,(left,right) in enumerate(zip(timeline[:-1],timeline[1:])):
        method="BE" if rule=="one_BE_after_edge" and left in event_set else "TR-BDF2"
        duration=right-left
        idx=duration,method
        if idx not in cache:
            cache[idx]=np.column_stack([linear_step(A,lambda _:np.zeros(2),e,duration*1e-12,method) for e in np.eye(2)])
        states[j+1]=cache[idx]@states[j]
        ns+=1 if method=="BE" else 2
    t=observation*1e-12
    current=states[np.searchsorted(timeline,observation),0]
    exact=V0*np.exp(-ALPHA*t)*np.sin(OMEGA*t)/(L*OMEGA)
    err=np.linalg.norm(current-exact)/np.linalg.norm(exact)
    return float(err),ns,t,current,exact


def run(out):
    source=json.loads((ROOT/"results/frozen_inputs.json").read_text())
    h=source["halfbridge_h_s"]
    ref=halfbridge_trial(source,h,"exact",True)
    numerical=halfbridge_trial(source,h,"TR-BDF2",True)
    bridge_err=float(np.linalg.norm(numerical[:,1]-ref[:,1])/np.linalg.norm(ref[:,1]))
    assert abs(bridge_err-8.6e-5)<=4e-5
    rows=[];traces={}
    for carrier in (1500.,15000.):
        for rule in ("independent","split","one_BE_after_edge"):
            for count in np.unique(np.r_[np.round(np.geomspace(250,8000,16)).astype(int),500]):
                err,solves,t,cur,exact=test_rlc(count,carrier,rule)
                rows.append({"base_steps":int(count),"step_us":STOP/count*1e6,"carrier_Hz":carrier,
                             "rule":rule,"relative_current_rms_error":err,"scalar_time_steps_in_solve_units":solves})
                if count==500:
                    traces[carrier,rule]=(t,cur,exact)
    assert np.array_equal(traces[1500.,"independent"][1],traces[15000.,"independent"][1])
    summary={"Fig7_branch1":{"published_current_relative_rms_error_at_100us":8.6e-5,"recalculated_relative_rms_error":bridge_err,
                            "frozen_atol":4e-5,"pass":True},
            "Fig7_isolated_branch":{"inductance_H":L,"capacitance_F":C,"resistance_ohm":R,"initial_voltage_V":V0,
                                   "undamped_Hz":1/(2*np.pi*np.sqrt(L*C)),"damped_Hz":OMEGA/(2*np.pi),"source_rounded_Hz":375.13},
            "rlc_error_map":rows}
    results=out/"results";results.mkdir(exist_ok=True,parents=True)
    (results/"rlc_errors.json").write_text(json.dumps(summary,indent=2)+"\n")
    fig,axes=plt.subplots(2,2,figsize=(10.7,6.7),layout="constrained")
    fig.suptitle("Event handling in a physically isolated RLC branch",size=16,weight="bold")
    colors={"independent":"#706c98","split":"#138184","one_BE_after_edge":"#b76736"}
    names={"independent":"Independent time grid","split":"Share event times","one_BE_after_edge":"One BE step after edges"}
    for (ax,bx),carrier in zip(axes.T,(1500.,15000.)):
        for rule in colors:
            t,cur,exact=traces[carrier,rule]
            ax.plot(t*1e3,cur-exact,color=colors[rule],lw=1.2,label=names[rule])
            points=[r for r in rows if r["carrier_Hz"]==carrier and r["rule"]==rule]
            bx.loglog([r["scalar_time_steps_in_solve_units"] for r in points],
                      [r["relative_current_rms_error"] for r in points],color=colors[rule],lw=1.7)
        ax.set(title=f"{carrier/1e3:g} kHz PWM · 100 µs base step",xlabel="Elapsed time (ms)",ylabel="Current error (A)")
        bx.set(xlabel="Implicit stage solves",ylabel="Relative current RMS error")
    axes[0,1].legend(fontsize=7.5,loc="upper right",frameon=True)
    for ax in axes.flat:
        ax.grid(alpha=.18);ax.spines[["top","right"]].set_visible(False)
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"event_handling.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
