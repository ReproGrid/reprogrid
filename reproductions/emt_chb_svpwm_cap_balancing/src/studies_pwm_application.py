import numpy as np

from scipy.linalg import expm

from scipy.sparse.linalg import expm_multiply

_CLARKE = np.array([[2,-1,-1],[0,np.sqrt(3),-np.sqrt(3)]])/3

_ANCHORS = {"zeroB":(1,0.),"fullA":(0,1.),"fullC":(2,1.)}

def chb_threelevel_plan(p,angle,spread,method):
    t=np.deg2rad(angle)
    target=p["Vtarget"]*np.array([np.cos(t),np.sin(t)])
    bank=200+(np.array(p["cell_initial_V"])-200)*spread
    current=np.array(p["instantaneous_currents_A"])
    active=_CLARKE*(bank[:,0]*np.sign(current))
    index,fixed=_ANCHORS[method]
    free=np.arange(3)!=index
    gains=np.zeros(3)
    gains[index]=fixed
    gains[free]=np.linalg.solve(active[:,free],target-fixed*active[:,index])
    selected=np.where(gains<0,2,0)
    volts=bank[np.arange(3),selected]
    polarity=np.sign(current)*np.where(gains<0,-1.,1.)
    duty=np.minimum(1.,abs(gains)*bank[:,0]/volts)
    realized=_CLARKE@(volts*polarity*duty)
    after=volts-current*polarity*duty/(p["fs_Hz"]*p["C_F"])
    return duty,polarity,selected,volts,after,realized,target

def chb_carrier_exact(p,duty,polarity,volts):
    start=(1-duty)/2
    edges=np.unique(np.r_[0.,1.,start,1-start])
    t_chosen=np.linspace(0.,1.,801)
    m=3
    base=np.zeros((2*m,2*m))
    base[:m,:m]=-np.eye(m)*p["R_ohm"]/p["L_H"]
    P=np.eye(m)-np.full((m,m),1/m)
    initial=np.r_[p["instantaneous_currents_A"],volts]
    z=np.zeros((t_chosen.size,2*m))
    integ=np.zeros(2)
    Ts=1/p["fs_Hz"]
    for k,(a,b) in enumerate(zip(edges[:-1],edges[1:])):
        pos=(a+b)/2
        active=polarity*((pos>=start)&(pos<=1-start)&(duty>0))
        A=base.copy()
        A[:m,m:]=P*active/p["L_H"]
        A[m:,:m]=-np.diag(active)/p["C_F"]
        fill=(t_chosen>=a)&(t_chosen<b if k<len(edges)-2 else t_chosen<=b)
        if np.any(fill):
            lin=t_chosen[fill]
            y0=expm(A*(lin[0]-a)*Ts)@initial
            z[fill]=y0[None,:] if len(lin)==1 else expm_multiply(A,y0,start=0.,stop=(lin[-1]-lin[0])*Ts,num=len(lin))
        integral_matrix=np.zeros((2*m+2,2*m+2))
        integral_matrix[:2*m,:2*m]=A
        integral_matrix[2*m:,m:2*m]=_CLARKE*active
        extended=expm(integral_matrix*(b-a)*Ts)@np.r_[initial,0.,0.]
        initial=extended[:2*m]
        integ+=extended[2*m:]/Ts
    return np.column_stack([t_chosen*Ts,z]),integ

def chb_balance_study(q):
    p=q["frozen_inputs"]
    traces,metrics,sweep={},{},{}
    largest_residual=0.
    max_regret=0.
    for angle in p["reference_angle_deg"]:
        for spread in p["imbalance_scales"]:
            root=f"angle{angle:g}_u{spread:g}"
            candidate=[]
            for method in p["selection_order"]:
                name=root+"_"+method
                duty,pol,slots,v,after,real,target=chb_threelevel_plan(p,angle,spread,method)
                error=float(np.linalg.norm(real-target))
                penalty=float(np.sum((after-after.mean())**2))
                candidate.append((error,penalty,method))
                trace,avg=chb_carrier_exact(p,duty,pol,v)
                traces[name]=trace
                metrics[name]={"selected_cell_indices":slots,"duty":duty,"polarity":pol,
                               "vector_error_at_frozen_voltage_V":error,"penalty_V_squared":penalty,
                               "mean_vector_with_dynamic_capacitance_V":avg,"held_voltage_end_V":after}
            feasible=[x for x in candidate if x[0]<1e-8]
            chosen=min(feasible,key=lambda x:x[1]) if feasible else min(candidate,key=lambda x:x[0])
            if feasible:
                max_regret=max(max_regret,chosen[1]-min(x[1] for x in feasible))
            largest_residual=max(largest_residual,chosen[0])
            sweep[root]=dict(chosen_method=chosen[2],candidate_error_costs=candidate)
    values={"selected_voltage_vector_error":largest_residual,"minimum_source_imbalance_regret":max_regret}
    return values,metrics,sweep,{},traces
