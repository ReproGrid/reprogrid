"""Test the measured switching duty against mean voltage, cable current and peak-to-peak swing."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import root
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from studies_converter_modes import shybrid_period

ROOT=Path(__file__).resolve().parents[1]


def run(out):
    p=json.loads((ROOT/"results/frozen_inputs.json").read_text())
    source=json.loads((ROOT/"results/scope_readings.json").read_text())
    duty=float(np.median([row["low_node_fraction"] for row in source["cycles"]]))
    target_pp=float(np.median([row["current_peak_to_peak_A"] for row in source["cycles"]]))
    rload=p["Vout"]/p["Iout"]
    nominal=shybrid_period({**p,"Rload":rload})[0]
    at_measured={**p,"D":duty,"Rload":rload}
    resistive=shybrid_period(at_measured)[0]
    fixed={**at_measured,"fixed_current_A":p["Iout"]}
    base,_,w=shybrid_period(fixed)
    def inverse(z):
        rez=shybrid_period({**fixed,"Rwire":z[0],"L":z[1]*1e-9})[0]
        return [rez[0]-source["scope_CH2_mean_V"],rez[2]-target_pp]
    solution=root(inverse,[.22,320])
    assert solution.success and np.max(np.abs(inverse(solution.x)))<1e-7
    R,L=map(float,solution.x)
    fitted,_,w_fit=shybrid_period({**fixed,"Rwire":R,"L":L*1e-9})
    summary={"median_low_switch_node_fraction":duty,"median_measured_current_pp_A":target_pp,
             "operating_point":["mean_output_V","mean_input_current_A","current_pp_A"],
             "fixed_current_load_A":p["Iout"],"equivalent_resistance_load_ohm":rload,
             "nominal_70pct_and_resistive_load":nominal.tolist(),"observed_duty_and_resistive_load":resistive.tolist(),
             "observed_duty_and_constant_current":base.tolist(),"scope_mean_output_V":source["scope_CH2_mean_V"],
             "scope_mean_input_A":source["scope_CH3_mean_A"],"frozen_nominal_voltage_atol_V":.15,
             "nominal_voltage_error_V":float(nominal[0]-3.3),
             "conditional_pair":{"equivalent_series_R_ohm":R,"equivalent_L_nH":L,"metrics":fitted.tolist(),
                                 "unused_mean_current_residual_A":float(fitted[1]-source["scope_CH3_mean_A"])},
             "implied_output_A_from_charge_balance":source["scope_CH3_mean_A"]*(2-duty)}
    result=out/"results";result.mkdir(exist_ok=True,parents=True)
    (result/"operating_point.json").write_text(json.dumps(summary,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.1,4.5),layout="constrained")
    fig.suptitle("Measured operating point of a cable-fed S-hybrid buck",fontsize=16,weight="bold")
    for wave,label,color in [(w,"Table III cable","#097b83"),(w_fit,"Joint voltage / ripple fit","#bb7146")]:
        ax.plot(wave[:,0]*1e9,wave[:,1],label=label,color=color,lw=2)
    ax.axhline(source["scope_CH3_mean_A"],color="#434956",ls=":",label="Fig. 17 current mean")
    ax.set(title="Independent current over one cycle",xlabel="Time (ns)",ylabel="Inductor current (A)")
    ax.legend(loc="best",fontsize=8,frameon=False)
    rs=np.linspace(.12,.28,27)
    for scale,label,color in [(1.,"278 nH, stated cable","#097b83"),(L/278,"Inductance inferred from ripple","#bb7146")]:
        outputs=[shybrid_period({**fixed,"Rwire":r,"L":p["L"]*scale})[0][0] for r in rs]
        bx.plot(rs*1000,outputs,color=color,lw=2,ls="--" if scale!=1. else "-",label=label)
    bx.axhline(source["scope_CH2_mean_V"],color="#434956",ls=":",label="Fig. 17 voltage mean")
    bx.scatter(R*1000,fitted[0],color="#783c1d",s=45,zorder=4)
    bx.set(title="DC output at the measured duty",xlabel="Effective series resistance (mΩ)",ylabel="Mean output voltage (V)")
    bx.legend(fontsize=8,frameon=False)
    for a in (ax,bx):
        a.grid(alpha=.17);a.spines[["top","right"]].set_visible(False)
    figures=out/"figures";figures.mkdir(exist_ok=True,parents=True)
    fig.savefig(figures/"operating_point.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
