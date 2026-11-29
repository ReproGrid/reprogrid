"""Duty convention, battery capability and charge ripple on a three-leg ferry bus."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
VIN, BUS, FSW, L = 650.,750.,8000.,.002
DV, IMAX = .01*BUS,320.
DLOW = 1 - VIN/BUS


def capacitance(power, duty):
    return (1-duty)*(power/BUS)/(DV*FSW)*1000  # mF, literal printed expression


def ripple(power, shifts):
    """Exact switched triangular-current quadrature split at every converter transition."""
    shifts=np.asarray(shifts)
    edges=np.unique([0.,1.,*shifts,*((shifts+DLOW)%1)])
    mean=power/(len(shifts)*VIN)
    swing=VIN*DLOW/(L*FSW)
    q=0.;t_out=[];q_out=[]
    for lo,hi in zip(edges[:-1],edges[1:]):
        mid=(hi+lo)/2
        phase=(mid-shifts)%1
        discharging=phase>DLOW
        output=mean+swing/2+(VIN-BUS)/(L*FSW)*(phase[discharging]-DLOW)
        current=output.sum()-power/BUS
        slope=discharging.sum()*(VIN-BUS)/(FSW*L)
        i_lo=current+slope*(lo-mid)
        times=np.linspace(0,hi-lo,33)
        if slope and 0 < -i_lo/slope < hi-lo:
            times=np.sort(np.r_[times,-i_lo/slope])
        charge=q+(i_lo*times+.5*slope*times**2)/FSW
        q=charge[-1];t_out.extend(times+lo);q_out.extend(charge)
    assert abs(q)<2e-14
    return np.array(t_out)/FSW,np.array(q_out)


def run():
    test_p=300e3
    results={"manuscript_pages":{"topology":4,"cap_expression":6,"battery_and_capacitors_table_II":8},
             "bus_V":BUS,"battery_V":VIN,"frequency_hz":FSW,"voltage_ripple_pp_V":DV,
             "source_mF":.87,"original_tolerance_mF":.03,"illustrative_total_bus_power_W":test_p,
             "total_output_current_A":test_p/BUS,"ideal_input_current_A":test_p/VIN,
             "battery_discharge_limit_A":IMAX,"ideal_power_limit_kW":VIN*IMAX/1000,
             "with_branch_copper_loss_limit_kW":(VIN*IMAX-.2*IMAX**2/3)/1000,
             "formula_cases":[],"charge_balance_cases":[]}
    for label,duty in [("low_side_gate",DLOW),("high_side_gate",1-DLOW)]:
        for share in [1.,.25]:
            c=float(capacitance(test_p*share,duty))
            results["formula_cases"].append({"d_definition":label,"d":duty,"bus_current_fraction":share,
                "C_mF":c,"within_frozen_band":abs(c-.87)<=.03})
    for p in [180e3,test_p]:
        for name,shifts in [("interleaved",[0,1/3,2/3]),("coincident",[0,0,0])]:
            t,q=ripple(p,shifts)
            results["charge_balance_cases"].append({"power_kW":p/1000,"gates":name,
                         "required_total_bus_C_mF":float(np.ptp(q)/DV*1000),
                         "ideal_battery_current_within_limit":p/VIN<=IMAX})
    assert [v["within_frozen_band"] for v in results["formula_cases"]]==[False,False,True,False]
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.3,4.3),constrained_layout=True)
    powers=np.linspace(40,320,300)
    for d,c,label in [(DLOW,"#38537f","d = low-side fraction"),(1-DLOW,"#bd642d","d = high-side fraction")]:
        ax.plot(powers,capacitance(powers*1e3,d),color=c,lw=2.4,label=label)
    ax.axvspan(VIN*IMAX/1000,320,color="#c4cbd0",alpha=.4,label="beyond ideal battery limit")
    ax.axhspan(.84,.90,color="#31877d",alpha=.43,label="reported value ± tolerance")
    ax.set(xlabel="Total DC-bus load (kW)",ylabel="Capacitance from sizing expression (mF)",title="Duty convention and current base")
    ax.legend(frameon=False,fontsize=8)
    for shifts,col,label in [([0,0,0],"#b95a28","coincident gates"),([0,1/3,2/3],"#167477","three interleaved gates")]:
        t,q=ripple(180e3,shifts);v=(q-q.min())/.004
        bx.plot(t*1e6,v,color=col,label=label,lw=2.3)
    bx.set(xlabel="Time within one switch period (µs)",ylabel="Voltage relative to minimum (V)",title="Predicted 180 kW ripple across 4 mF")
    bx.legend(frameon=False,fontsize=8)
    for panel in (ax,bx):
        panel.spines[["right","top"]].set_visible(False);panel.grid(axis="y",alpha=.18)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175)
    plt.close(fig)

if __name__=="__main__":
    run()
