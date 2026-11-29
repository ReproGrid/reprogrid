"""Cycle-mean winding balance for three coupled synchronous buck converters."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.linalg import expm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
VIN=np.array([8.25,12.5,30.])
TARGET=np.array([3.3,5.,12.])
LOAD=np.array([4.1,10.,36.])
SELF=np.array([67.58,223.47,1253.])*1e-6
COUPLING=np.array([[1.,.79,.8],[.79,1.,.8],[.8,.8,1.]])
M=np.sqrt(np.outer(SELF,SELF))*COUPLING
DUTY,F=.4,1e5


def stages(cap,duty):
    # x=(i1,i2,i3,v1,v2,v3); last coordinate is the unity affine source.
    inv=np.linalg.inv(M)
    a=np.zeros((7,7))
    a[:3,3:6]=-inv
    a[3:6,:3]=np.eye(3)/cap
    a[3:6,3:6]=-np.diag(1/(cap*LOAD))
    on=a.copy()
    on[:3,6]=inv@VIN
    maps=[expm(on*duty/F),expm(a*(1-duty)/F)]
    cycle=maps[1]@maps[0]
    initial=np.r_[np.linalg.solve(np.eye(6)-cycle[:6,:6],cycle[:6,6]),1.]
    assert max(abs((cycle@initial)-initial))<1e-9
    states=[]
    x=initial.copy()
    # Augment each stage once more to integrate the three voltages exactly.
    integ=np.zeros(3)
    for matrix,time in [(on,duty/F),(a,(1-duty)/F)]:
        system=np.zeros((10,10));system[:7,:7]=matrix;system[7:,3:6]=np.eye(3)
        sol=expm(system*time)@np.r_[x,np.zeros(3)]
        integ+=sol[7:]
        propagation=expm(matrix*time/160)
        for _ in range(160):
            states.append(x.copy());x=propagation@x
    return integ*F,np.stack(states)[:,:3]


def run(out):
    obs=json.loads((ROOT/"results/native_summary.json").read_text())
    diagnostics=[]
    for row in obs:
        duration=np.diff(row["window_us"])[0]*1e-6
        dv=M@(np.array(row["final_A"])-row["initial_A"])/duration
        effective=(np.array(row["mean_V"])+dv)/VIN
        diagnostics.append({**row,"average_winding_voltage_V":dv.tolist(),"voltage_equivalent_duty":effective.tolist(),
                            "excess_on_time_equivalent_ns":((effective-DUTY)/F*1e9).tolist()})
    periodic={}
    for cap in (22.,220.):
        voltage,waves=stages(cap*1e-6,DUTY)
        assert np.all(abs(voltage-TARGET)<=.02)
        periodic[str(cap)]={"mean_V":voltage.tolist(),"ripple_A":np.ptp(waves,axis=0).tolist(),
                            "voltage_within_frozen_0p02_V":(abs(voltage-TARGET)<=.02).tolist()}
    v_up=VIN*(1-DUTY)
    slope=np.linalg.solve(M,v_up)
    apparent=(v_up/slope*1e6)
    up=np.array([74.,2533.,10249.]);down=np.array([73.8,2658.,13590.]);band=np.array([2.5,122.,538.])
    five={"measured_up_uH":up.tolist(),"measured_down_uH":down.tolist(),"printed_plus_minus_uH":band.tolist(),
          "recomputed_apparent_uH":apparent.tolist(),"within_reported_up_interval":(abs(apparent-up)<=band).tolist(),
          "within_reported_down_interval":(abs(apparent-down)<=band).tolist(),"reported_model_Table_VI_uH":[76.,2974.,13250.],
          "reconstructed_ripple_A":(slope*DUTY/F).tolist(),"archived_hardware_ripple_readout_A":[.28,.018,.006],
          "frozen_per_winding_ripple_atol_A":[.065,.025,.015]}
    result=out/"results";result.mkdir(parents=True,exist_ok=True)
    (result/"winding_balance.json").write_text(json.dumps({"table_V":five,"native_balance":diagnostics,"periodic":periodic},indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.2,4.9),layout="constrained")
    fig.suptitle("Three coupled windings at the same 40% duty ratio",fontsize=16,weight="bold")
    _,current=stages(22e-6,DUTY)
    t=np.r_[np.arange(160)*4/160,4+np.arange(160)*6/160]
    for j,color in enumerate(["#167d86","#ab6439","#636687"]):
        pp=np.ptp(current[:,j])
        centered=(current[:,j]-(current[:,j].max()+current[:,j].min())/2)/pp
        ax.plot(np.r_[t,t+10],np.tile(centered,2)*.55+2-j,color=color,lw=2)
        ax.text(.15,2.33-j,f"Winding {j+1}  ·  {pp*1000:.2f} mApp",fontsize=8,color=color)
    ax.set(ylim=(-.44,2.65),xlim=(0,20),yticks=[],xlabel="Time in periodic steady state (µs)",
           title="Ripple at 22 µF per port")
    ax.set_ylabel("Each trace scaled to its own peak-to-peak swing")
    labels=["Winding 1","Winding 2","Winding 3"]
    x=np.arange(3)
    bx.errorbar(x-.09,up,yerr=band,capsize=3,fmt="o",color="#167d86",label="Table V rising ramp")
    bx.errorbar(x+.09,down,yerr=band,capsize=3,fmt="s",color="#ab6439",label="Table V falling ramp")
    bx.scatter(x,apparent,marker="x",s=55,color="#353859",label="Matrix model")
    bx.set(yscale="log",xticks=x,xticklabels=labels,ylabel="Apparent inductance (µH)",title="Independent ramp measurements")
    bx.legend(fontsize=7,loc="lower right")
    for a in (ax,bx):
        a.grid(alpha=.16);a.spines[["top","right"]].set_visible(False)
    figures=out/"figures";figures.mkdir(parents=True,exist_ok=True)
    fig.savefig(figures/"winding_balance.png",dpi=160,metadata={"Software":"ReproGrid"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT)
    run(parser.parse_args().out)
