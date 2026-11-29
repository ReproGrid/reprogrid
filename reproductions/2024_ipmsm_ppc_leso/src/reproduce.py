"""Separate q-axis torque, saliency-assisted torque and feasible terminal voltage."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq,minimize_scalar

ROOT=Path(__file__).resolve().parents[1]
P,PSI,LD,LQ,R=4,.432,.00932,.01414,.602
OMEGA=157.*P
TARGET=72.
K=1.5*P


def torque(d,q):
    return K*(PSI+(LD-LQ)*d)*q


def circle(radius):
    result=minimize_scalar(lambda d:-torque(d,np.sqrt(max(0.,radius**2-d*d))),
                           bounds=(-radius,0), method="bounded",options={"xatol":1e-10})
    return result.x,-result.fun


def voltage(d,q):
    vd=R*d-OMEGA*LQ*q
    vq=R*q+OMEGA*(LD*d+PSI)
    return np.sqrt(3)*np.hypot(vd,vq)  # Ideal linear SVPWM bound for DC bus


def run():
    required=brentq(lambda radius:circle(radius)[1]-TARGET,20,32)
    best_d,_=circle(required)
    best_q=np.sqrt(required**2-best_d**2)
    target_q=lambda d:TARGET/(K*(PSI+(LD-LQ)*d))
    rms_peak=np.sqrt(2)*20
    # The intersections bracket all load angles that can supply 72 N m at this current.
    boundary=lambda d:d*d+target_q(d)**2-rms_peak**2
    lo=brentq(boundary,-rms_peak,best_d);hi=brentq(boundary,best_d,rms_peak)
    res=minimize_scalar(lambda d:voltage(d,target_q(d)),bounds=(lo,hi),method="bounded")
    vmin,dmin=min((voltage(d,target_q(d)),d) for d in [lo,res.x,hi])
    checks=[]
    for label,cap in [("20 A phase peak",20.),("20 A phase RMS (sinusoidal)",rms_peak)]:
        d,t=circle(cap)
        sweep=np.linspace(-cap,cap,20001)
        assert abs(t-np.max(torque(sweep,np.sqrt(np.maximum(0,cap**2-sweep**2)))))<1e-5
        qaxis=float(torque(0,cap))
        checks.append({"convention":label,"peak_current_A":cap,"zero_d_torque_Nm":qaxis,
          "zero_d_within_frozen_rating_tolerance":abs(qaxis-TARGET)<=1.5,
          "maximum_electromagnetic_torque_Nm":float(t),"best_d_A":float(d),
          "rating_reachable_on_circle_or_inside":bool(t>=TARGET)})
    assert checks[0]["maximum_electromagnetic_torque_Nm"] < 70.5
    assert checks[1]["maximum_electromagnetic_torque_Nm"] > 73.5
    results={"source_table":"I, accepted PDF p. 7", "rated_mechanical_speed_rad_per_s":157,
             "rated_torque_Nm":TARGET,"prior_zero_d_tolerance_Nm":1.5,"assumed_balanced_linear_SVPWM":True,
             "inputs":{"pole_pairs":P,"flux_Wb":PSI,"Ld_H":LD,"Lq_H":LQ,"R_ohm":R},
             "cases":checks,"minimum_peak_current_for_72_Nm_A":required,"minimum_phase_rms_A":required/np.sqrt(2),
             "MTPA_for_72_Nm":{"d_A":best_d,"q_A":best_q,"minimum_dc_bus_at_this_point_V":voltage(best_d,best_q)},
             "minimum_dc_bus_across_20_rms_A_disk_for_72_Nm_V":vmin,
             "minimum_bus_point":{"d_A":dmin,"q_A":target_q(dmin)},
             "measured_dc_bus_available":False}
    (ROOT/"results/diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10.2,4.4),constrained_layout=True)
    D,Q=np.meshgrid(np.linspace(-32,10,261),np.linspace(0,32,251))
    image=ax.contourf(D,Q,torque(D,Q),levels=np.arange(0,118,4),cmap="viridis")
    ax.contour(D,Q,torque(D,Q),levels=[72],colors="white",linewidths=2)
    angles=np.linspace(0,np.pi,400)
    for radius,col,label in [(20.,"#ef9041","20 A peak"),(rms_peak,"#9bdbeb","20 A RMS")]:
        ax.plot(radius*np.cos(angles),radius*np.sin(angles),color=col,lw=2.1,label=label)
    ax.scatter(best_d,best_q,c="white",edgecolors="black",zorder=4,label="minimum current at 72 N m")
    ax.set(xlim=(-32,10),ylim=(0,32),xlabel="d-axis current (A peak)",ylabel="q-axis current (A peak)",title="Electromagnetic torque and current limits")
    ax.legend(fontsize=8,loc="lower left");fig.colorbar(image,ax=ax,label="Torque (N m)")
    ds=np.linspace(lo,hi,250);qs=target_q(ds)
    bx.plot(ds,voltage(ds,qs),color="#237e78",lw=2.5)
    bx.scatter([dmin,best_d],[vmin,voltage(best_d,best_q)],c=["#c76b2e","#385577"],s=42)
    for d,v,label,delta in [(dmin,vmin,"minimum bus",(8,8)),(best_d,voltage(best_d,best_q),"minimum current",(-64,12))]:
        bx.annotate(label,(d,v),xytext=delta,textcoords="offset points",fontsize=8)
    bx.set(xlabel="d-axis current on 72 N m contour (A peak)",ylabel="Required ideal DC-bus voltage (V)",title="72 N m at 157 rad/s within 20 A RMS")
    bx.spines[["right","top"]].set_visible(False);bx.grid(axis="y",alpha=.18)
    fig.savefig(ROOT/"figures/diagnostic.png",dpi=175)
    plt.close(fig)

if __name__=="__main__":
    run()
