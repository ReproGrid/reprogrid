"""Integer clock events and fixed-delay PHIL stability for a resistive interface."""
import numpy as np
from scipy.optimize import brentq
from output import canvas,save

# Time in this event model is counted in thirds of a microsecond.
PI=200
RATIO=1/1.005
ZETA=.63
WN=6523.28


def ceil_time(t,period,phase=0):
    return phase+((t-phase+period-1)//period)*period


def delay(step,phases):
    # The table gives 2 us fibre plus the controller handshake for short DRTS
    # periods; periods longer than the interface clock have 4 us total transport.
    transport=6+max(PI-step,0)
    received=ceil_time(step+transport,PI,phases)
    response=received+PI+(0 if step<PI else 6)
    return ceil_time(response,step)


def loop(w,td):
    return RATIO*np.exp(-1j*w*td)/(1-(w/WN)**2+2j*ZETA*w/WN)


def main():
    phases=np.arange(PI)
    fig,(left,right)=canvas("Clock alignment and fixed-delay PHIL stability")
    vals=np.array([delay(3*d,phases)/3 for d in range(10,101)])
    m=left.pcolormesh(phases/3,np.arange(10,101),vals,shading="nearest",cmap="viridis",rasterized=True)
    cb=fig.colorbar(m,ax=left,pad=.02);cb.set_label("Loop delay (µs)")
    left.set(title="Case A loop delay",xlabel="Relative clock phase (µs)",ylabel="DRTS step (µs)")
    source={10:(140,210,7),20:(140,240,4),30:(150,210,2),50:(160,240,2),80:(160,240,1)}
    table=[]
    for d,(lo,hi,n) in source.items():
        seq=np.unique(delay(3*d,phases))//3
        result=[int(seq.min()),int(seq.max()),len(seq)-1]
        table.append(dict(step_us=d,published=[lo,hi,n],recomputed=result,
                          frozen_absolute_tolerance=[0,0,0],within=[a==b for a,b in zip((lo,hi,n),result)],
                          grid_endpoint_residues_us=[lo%d,hi%d],labelled_span_in_DRTS_steps=(hi-lo)/d))
    # At each unity-gain crossing, a further time delay changes the open-loop
    # phase by -wT. Count complete Nyquist encirclements independently.
    wm=WN*np.sqrt(1-2*ZETA**2)
    crosses=[brentq(lambda w:abs(loop(w,0))-1,a,b) for a,b in ((0,wm),(wm,2*WN))]
    tcrit=min((np.pi+np.angle(loop(w,0)))/w for w in crosses)
    sweep=np.linspace(350,760,411)
    for w,cl in zip(crosses,("#456b9f","#1a827a")):
        margins=np.degrees(np.pi+np.angle(loop(w,0))-w*sweep*1e-6)
        right.plot(sweep,margins,color=cl,lw=2,label=f"{w/(2*np.pi):.1f} Hz crossover")
    right.axhline(0,color="#6b737c",lw=.9)
    right.axvline(tcrit*1e6,color="#ac5939",ls=":",label=f"Critical {tcrit*1e6:.1f} µs")
    right.set(xlabel="Fixed loop delay (µs)",ylabel="Phase margin (degrees)",title="Two unity-gain crossings")
    right.legend(frameon=False,fontsize=8)
    omega=np.r_[0.,np.geomspace(.01,1e8,30000)]
    fp=[]
    for td,ref in ((450,True),(550,True),(650,False)):
        contour=loop(omega,td*1e-6)
        path=1+np.r_[np.conj(contour[:0:-1]),contour]
        n=int(np.rint(np.sum(np.angle(path[1:]/path[:-1]))/(2*np.pi)))
        fp.append(dict(delay_us=td,paper_stable=ref,nyquist_winding=n,recomputed_stable=(n==0)))
    assert all(r['paper_stable']==r['recomputed_stable'] for r in fp)
    assert [r['recomputed'] for r in table]==[[140,210,7],[140,220,4],[150,210,2],[150,250,2],[160,240,1]]
    save(fig,dict(reference="Table I (Case A) p. 8; Fig. 5 and corresponding stability discussion p. 6.",
                  clock_tick_us=1/3,pi_period_us=PI/3,table_I_selected=table,
                  fixed_delay=fp,nominal_plant=dict(impedance_ratio=RATIO,damping_ratio=ZETA,natural_frequency_rad_s=WN),
                  gain_crossovers_rad_s=crosses,critical_us=tcrit*1e6),
         ["DRTS_step_us","PI_phase_us","loop_delay_us"],((d,q/3,x) for d,row in zip(range(10,101),vals) for q,x in enumerate(row)))

if __name__=="__main__":
    main()
