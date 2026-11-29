"""Reconstruct one 8 kHz switch cycle from two nonsimultaneous measurements."""
import numpy as np
from output import canvas,save

DWELL=np.array([26.18,31.47,36.91,30.44])*1e-6
EDGES=np.r_[0.,np.cumsum(DWELL)]
MID=(EDGES[1:3]+EDGES[2:4])/2
MEASURED=np.array([-5.20,4.61,.59])
PRINTED=np.array([[22237,-2987,-19251],[19330,49824,-66153],[-21749,2921,18828],[-15841,-49889,65731]],dtype=float)


def winding_slopes(angle,split):
    arm=np.array([[0,0],[1,0],[1,1],[0,1]])
    volt=np.column_stack([np.zeros(4),540*(arm+split-1)])
    cs,sn=np.cos(angle),np.sin(angle)
    r=np.array([[cs,-sn],[sn,cs]])
    winding=np.array([[1.,0],[-.5,np.sqrt(3)/2],[-.5,-np.sqrt(3)/2]])
    L=r@np.diag([.0042,.0101])@r.T
    return np.linalg.solve(L,(volt@(2*winding/3)).T).T@winding.T


def reconstruct(slopes,sample_t):
    delta=np.vstack([np.zeros(3),np.cumsum(slopes*DWELL[:,None],axis=0)])
    def offset(t):
        return np.array([np.interp(t,EDGES,delta[:,j]) for j in range(3)])
    early,late=map(offset,sample_t)
    # Transport the measured B-C difference to the later A sample, impose
    # three-wire closure at this instant, and propagate to the other times.
    diff=4.14+(late[1]-early[1])-(late[2]-early[2])
    at_late=np.array([-5.,(diff+5.)/2,(5.-diff)/2])
    all_nodes=delta+at_late-late
    return all_nodes,(DWELL@(all_nodes[:-1]+all_nodes[1:]))/(2*sum(DWELL))


def main():
    fig,(left,right)=canvas("Single-shunt currents during one switching cycle")
    nominal=winding_slopes(np.deg2rad(66),.5)
    nodes,physical=reconstruct(nominal,MID)
    _,literal=reconstruct(PRINTED,MID)
    _,bare=reconstruct(np.zeros((4,3)),MID)
    for i,(phase,color) in enumerate(zip("ABC",("#256d95","#b56236","#268578"))):
        left.plot(EDGES*1e6,nodes[:,i],color=color,lw=2.5,label=f"Phase {phase}")
        left.axhline(physical[i],lw=.7,color=color,ls=":")
    for t in MID: left.axvline(t*1e6,ls="--",c="#74818c",lw=.9)
    left.set(title="Independent three-wire reconstruction",xlabel="Time in 125 µs PWM period (µs)",ylabel="Phase current (A)")
    left.legend(frameon=False,fontsize=9)
    # Change only the assumed timing/rotor angle applied to the same two readings.
    angles=np.linspace(60,72,75)
    offsets=np.linspace(-3,3,65)
    sweep=[]; surface=[]
    for delta in offsets:
        row=[]
        for angle in angles:
            _,estimate=reconstruct(winding_slopes(np.deg2rad(angle),.5),MID+delta*1e-6)
            err=float(max(abs(estimate-MEASURED)));sweep.append([angle,delta,err]);row.append(err)
        surface.append(row)
    hm=right.pcolormesh(angles,offsets,surface,cmap="viridis",shading="nearest",rasterized=True)
    right.contour(angles,offsets,surface,levels=[.02],colors="white",linewidths=1.2)
    fig.colorbar(hm,ax=right,pad=.02,label="Maximum phase error (A)")
    right.plot(66,0,"o",ms=6,mec="black",c="#ffd15a",label="Nominal timing")
    right.set(title="Angle and sampling sensitivity",xlabel="Rotor electrical angle (degrees)",ylabel="Common assumed sample shift (µs)")
    right.legend(frameon=True,fontsize=8)
    assert np.all(abs(physical-MEASURED)<=.02) and np.array_equal(abs(literal-MEASURED)<=.02,[False,True,True])
    save(fig,dict(reference="Table I, Table II and Fig. 3 discussion, accepted manuscript p. 4.",
                  phase_order=["A","B","C"],raw_samples_A=[4.14,5.],measured_cycle_averages_A=MEASURED.tolist(),frozen_tolerance_A=.02,
                  uncorrected_A=bare.tolist(),published_slope_replay_A=literal.tolist(),physical_slope_replay_A=physical.tolist(),
                  max_errors_A=dict(uncorrected=float(max(abs(bare-MEASURED))),source_slopes=float(max(abs(literal-MEASURED))),physical=float(max(abs(physical-MEASURED)))),
                  source_slope_sum_A_s=PRINTED.sum(axis=1).tolist(),physical_slope_sum_A_s=nominal.sum(axis=1).tolist()),
         ["electrical_angle_deg","assumed_sample_shift_us","max_abs_error_A"],sweep)

if __name__=="__main__":
    main()
