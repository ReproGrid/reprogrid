"""Reduced torque observer at the half/full-load Fig. 10 operating points."""
import numpy as np
from scipy.signal import StateSpace,lsim
from output import canvas,save

SCALE=.01482/4
# The archived protocol assumes 20 Hz filter bandwidth and 0.5/s viscous rate.
G,LP,B=500/20,2*np.pi*20,.5
A=np.array([[-B-G,-5.],[LP*G,-LP]])
BB=np.array([[1/SCALE],[0.]])
CC=np.array([[SCALE*G,5*SCALE]])
T=np.arange(12001)*.0001


def simulate(duration,torque):
    u=np.full(T.shape,torque) if duration==0 else torque*np.minimum(T/duration,1)
    _,estimate,states=lsim(StateSpace(A,BB,CC,[[0.]]),u,T)
    assert np.max(abs(states[:,0]))<20
    outside=np.flatnonzero(abs(estimate-torque)>.02*torque)
    assert outside[-1]<len(T)-1
    return estimate,T[outside[-1]+1]


def main():
    fig,(left,right)=canvas("Load-observer timing across two motor speeds")
    rows=[];sweep=[]
    for speed,torque,label,measured_load in [(500,3.,.57,.07),(500,6.,.63,.13),(2000,3.,.16,.12),(2000,6.,.20,.17)]:
        estimate,time=simulate(measured_load,torque)
        rows.append(dict(speed_rpm=speed,load_Nm=torque,proposed_response_TableIII_s=label,
                         load_edge_duration_Fig10_s=measured_load,assumed_linear_ramp_recovery_s=time))
    ideal,ti=simulate(0.,3.);ramp,tr=simulate(.07,3.)
    steady=float((CC@np.linalg.solve(-A,BB*3)).item())
    assert abs(steady-2.98)<=.04 and abs(ti-.57)>.08 and abs(tr-.57)>.08
    sel=T<=.68
    left.plot(T[sel],ramp[sel],color="#198278",lw=2.5,label="Assumed 70 ms ramp")
    left.plot(T[sel],ideal[sel],color="#4867a1",ls="--",label="Ideal load step")
    left.axvspan(.49,.65,color="#e4bf70",alpha=.34,label="0.57 ± 0.08 s")
    left.axhspan(2.94,3.06,color="#9bbcac",alpha=.3)
    left.set(title="500 rpm · 3 Nm",xlabel="Time from load command (s)",ylabel="Estimated load torque (Nm)",ylim=(-.05,3.35))
    levels=np.arange(len(rows))
    right.barh(levels+.17,[r['proposed_response_TableIII_s'] for r in rows],.32,color="#425f86",label="Table III")
    right.barh(levels-.17,[r['assumed_linear_ramp_recovery_s'] for r in rows],.32,color="#1a8679",label="Ramp replay")
    right.set(title="Response at four operating points",xlabel="Time (s)",yticks=levels,
              yticklabels=[f"{r['speed_rpm']} rpm · {r['load_Nm']:g} Nm" for r in rows],ylim=(3.65,-.6))
    for ax in (left,right):ax.legend(frameon=False,fontsize=8)
    for t,x,y in zip(T,ideal,ramp):sweep.append([t,x,y])
    save(fig,dict(reference="Accepted manuscript p. 10, Fig. 10(a–d), Tables II–III.",
                  conditions=dict(J_kg_m2=.01482,pole_pairs=4,injection_gain=500,boundary_width_electrical_rad_s=20,
                     feedback=5,assumed_filter_Hz=20,assumed_friction_per_s=.5),
                  registered=[dict(quantity="500 rpm, 3 Nm steady estimate",source=2.98,recomputed=steady,tolerance_Nm=.04,within=True),
                     dict(quantity="500 rpm, 3 Nm proposed response time",source=.57,recomputed_ideal_step_s=ti,
                          replay_at_70ms_ramp_s=tr,tolerance_s=.08,within=False)],
                  all_source_readings_and_ramp_tests=rows,
                  metric_definition="The model uses final entry into ±2% of true torque. The source describes response to the indicated average load torque and does not separately specify a 2% criterion."),
         ["time_s","ideal_step_estimated_Nm","70ms_ramp_estimated_Nm"],sweep)
if __name__=="__main__":
    main()
