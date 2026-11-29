"""Independent exact-switch consistency and near-term FCS predictions."""
import itertools
import numpy as np
from scipy.integrate import solve_ivp
from model import cost,physical,physical_affine,printed,references,zoh


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    theta=2*np.pi*np.arange(720)/720
    refs,vll=references(p,theta,p["Vm"])
    x0=np.array(q["initial"])
    u=np.r_[x0[5:],p["Vin"]]
    modes=[(1,0,0),(1,1,0),(1,0,1),(1,1,1),(0,1,1),(0,1,0),(0,0,1),(0,0,0)]
    ti=np.linspace(0,2*p["Ts"],101)
    baser=(0,0,0)
    A,b=physical_affine(p,baser,"phase-resistance")
    P,k=printed(p,baser,modes[0])
    true=np.array([np.column_stack(zoh(A,b,t))@np.r_[x0,1] for t in ti])
    literal=np.array([np.column_stack(zoh(P,k@u,t))@np.r_[x0[:5],1] for t in ti])
    direct=solve_ivp(lambda t,x:physical(x,p,baser,"phase-resistance")[0],
                    [0,ti[-1]],x0,t_eval=ti,rtol=1e-11,atol=1e-11).y.T
    switched_energy=[]
    for x in true:
        dx,v,cap_i=physical(x,p,baser,"phase-resistance")
        capacities=np.array([p["C"]]*2+[p["Lx"]]+[p["L"]]*2+[p["Ccoupling"]]*2)
        power=p["Vin"]*sum(x[2:5])-sum(v*v)/p["R"]
        switched_energy.append(abs(np.dot(capacities*x,dx)-power))
    xswap=[1,0,2,4,3,6,5]
    swapped=zoh(A,b,ti[-1])
    equiv=swapped[0]@x0[xswap]+swapped[1]
    phi=np.linalg.matrix_rank(P)
    readings=[]
    accepted=set()
    for r in q["resistance"]:
        mats=[]
        for mode in modes:
            mpl,mH=printed(p,(r,r,r),mode)
            F=np.column_stack([zoh(mpl,h,p["Ts"])[1] for h in mH.T])
            mats.append((zoh(mpl,mH[:,0]*0,p["Ts"])[0],F))
        ref=references(p,np.array([0,p["Ts"]*2*np.pi*p["f"]]),p["Vm"])[0][:,1:]
        chosen,glimpse,same,scores,_,_=cost(cfg,x0[:5],u,mats,ref)
        accepted.add(tuple(chosen))
        for topology,stiff in itertools.product(["phase-resistance","three-wire-star"],[False,True]):
            M,s=physical_affine(p,(r,r,r),topology,stiff)
            F,k0=zoh(M,s,p["Ts"])
            v=F@x0+k0
            _,vt,_=physical(v,p,(r,r,r),topology,stiff)
            readings.append(dict(resistance=r,load_reference=topology,hold_capacitors=stiff,
               vBN=vt[0],vCN=vt[1],winning_all_modes_1based=[int(i)+1 for i in chosen],
               same_switch_1based=same+1,one_step_1based=glimpse+1,
               score_exhaustive=scores[chosen],score_same=float(scores[same,same])))
    duty=refs[:,1:]/(p["Vin"]+refs[:,1:])
    peak=np.max(abs(vll),axis=0)
    i_max=p["Vm"]/np.sqrt(3)/p["R"]
    tests={
       "figure_3_mode_1_exact_zoh_and_direct_time_integration":np.max(abs(direct-true))<1e-6,
       "mode_1_energy_conservation":max(switched_energy)<5e-11,
       "figure_1_symmetric_components_have_symmetric_mode_1":max(abs(equiv-true[-1,xswap]))<1e-11,
       "equations_1_to_7_produce_balanced_line_voltage":max(abs(peak-p["Vm"]))<1e-10,
       "all_64_candidate_scores_are_finite":scores.shape==(8,8) and np.all(np.isfinite(scores)),
       "exact_augmented_zoh_regular_for_ideal_components":phi<5 and np.isfinite(literal).all(),
       "source_19_duty_cycle_range":abs(np.max(duty)-2/3)<1e-11 and abs(np.min(duty))<1e-11,
    }
    return dict(doi=cfg["doi"],checks=tests,source_matrix_rank=phi,horizon_delta_v_25us=(true[50,:2]-literal[50,:2]).tolist(),
          horizon_delta_v_50us=(true[-1,:2]-literal[-1,:2]).tolist(),
          physical_v_25us=true[50,:2].tolist(),literal_v_25us=literal[50,:2].tolist(),
          source_dc_utilization=float(max(peak)/p["Vin"]),ideal_3phase_power=1.5*p["R"]*i_max**2,
          star_i_peak=i_max, max_duty=float(np.max(duty)),mode1_energy_residual=max(switched_energy),sensitivity=readings),{
          "terminal":np.column_stack([ti*1e6,true[:,:2],literal[:,:2]]),
          "refs":np.column_stack([theta/(2*np.pi*p["f"]),vll,duty])}
