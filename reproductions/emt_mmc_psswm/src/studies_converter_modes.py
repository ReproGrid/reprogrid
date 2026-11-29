import numpy as np

from studies_bridges import linear_event_trace

def ps_switches(p,m=None,d=None,shift=0.,resistance=None):
    n=p["N"]; fc=p["fc"]; f=p["f"]
    m=p["M"] if m is None else m
    d=p["d"] if d is None else d
    r=p["R"] if resistance is None else resistance
    # Arm order is A upper/lower, B upper/lower.
    sign=np.array([-1.,1.,1.,-1.])
    phase=np.broadcast_to(np.arange(n)/n,(4,n)).copy()
    phase[1::2]+=shift
    levels=[]
    cuts=[0.,.5,1.]
    for half in (0,1):
        duty=(1+d+(-1)**half*sign*m)/2
        for arm in range(4):
            for offset in phase[arm]:
                for endpoint in (.5-duty[arm]/2,.5+duty[arm]/2):
                    t=(np.arange(-2,fc/f+2)+endpoint-offset)*f/fc
                    cuts.extend(t[(t>half/2)&(t<(half+1)/2)])
        levels.append(duty)
    edges=np.unique(np.round(cuts,14))
    samples=(edges[1:]+edges[:-1])/2
    stamps=[]
    gate_states=[]
    scale=np.r_[np.full(2,1/p["Ldc"]),1/p["Lac"],np.full(4*n,1/p["C"])]
    for mid,duty in zip(samples,np.asarray(levels)[(samples>=.5).astype(int)]):
        ctrl=(abs(2*((mid*fc/f+phase)%1)-1)<duty[:,None]).astype(float)
        arms=np.zeros((4,4*n))
        for k,g in enumerate(ctrl):
            arms[k,k*n:(k+1)*n]=g
        gate_states.append(arms)
        mat=np.zeros((4+4*n,4+4*n))
        mat[0,3:-1]=-(arms[0]+arms[1])/2
        mat[1,3:-1]=-(arms[2]+arms[3])/2
        mat[:2,-1]=p["Vdc"]/2
        mat[2,2]=-r
        mat[2,3:-1]=(-arms[0]+arms[1]+arms[2]-arms[3])/2
        # Each series capacitor carries its own arm current only when inserted.
        mat[3:-1,:3]=np.vstack([arms[k,k*n:(k+1)*n,None]*np.array(ts)
                               for k,ts in enumerate(((.5,0,.5),(.5,0,-.5),(0,.5,-.5),(0,.5,.5)))])
        mat[:-1]*=scale[:,None]
        stamps.append(mat)
    initial=np.r_[p["Pnom"]/p["Vdc"],p["Pnom"]/p["Vdc"],-p["Vdc"]/r,
                  np.full(4*n,p["Vdc"]/n)]
    def output(x,i):
        v=gate_states[i]@x[3:]
        return [x[2],(-v[0]+v[1]+v[2]-v[3])/2,(x[0]+x[1])/2,*v]
    trace=linear_event_trace(edges,stamps,initial,f,output,16)
    mid=(edges[:-1]+edges[1:])/2/f
    vols=np.array([output(initial,i)[1] for i in range(len(mid))])
    positive=mid<.5/f
    nlevels=np.unique(np.rint(vols[positive]/(p["Vdc"]/n)).astype(int))
    time_high=mid[positive][np.r_[True,np.diff(vols[positive])!=0]]
    ref={"initial":initial,"midpoints":mid,"nominal_step_V":vols,"analytical_levels":nlevels,
         "visible_high_half_changes":len(time_high),
         "switched_state_cardinalities":np.array([[np.count_nonzero(v) for v in u] for u in gate_states])}
    return ref,trace

def psswm_study(q):
    p=q["frozen_inputs"]
    ref,tr=ps_switches(p)
    sensitivity={}
    for field,values in {"m":[.75,.80,.88],"d":[0.,.025,.075],"shift":[0.,.125,.25],
                         "resistance":[.8*p["R"],p["R"],1.2*p["R"]]}.items():
        sensitivity[field]=[]
        for v in values:
            test,wave=ps_switches(p,**{field:v})
            sensitivity[field].append({"value":v,"output_levels":test["analytical_levels"],
                "first_cycle_load_peak_A":np.max(abs(wave[:,1])),"dc_ripple_pp_A":np.ptp(wave[:,3])})
    return {"ac_steps_pu":ref["analytical_levels"],"ripple_Hz":p["N"]*p["fc"]},ref,sensitivity,{},{"rated":tr}
