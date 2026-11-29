"""Original three feeders with independent power and angle calculations."""
import numpy as np
from scipy.optimize import root


def ports(cfg,pload,qload,rscale,angle_delta=0):
    t,f=cfg["table_ii"],cfg["fig12"]
    v=t["voltage_ll_rms_v"]
    impedance=complex(rscale*t["branch_r_ohm"],t["branch_x_ohm"])
    s_load=complex(pload,qload)
    s_b=f["bess_injection_w"]
    n=t["reactive_droop_v_per_var"]
    def equations(x):
        e=np.array([x[0]*np.exp(1j*(x[4]+angle_delta/2)),
                    x[1]*np.exp(1j*(x[4]-angle_delta/2)),x[2]+1j*x[3]])
        point=x[5]
        i=(e-point)/impedance
        s=e*i.conjugate()
        pcc=point*np.sum(i.conjugate())-s_load
        residual=np.r_[(x[:2]-v+n*s[:2].imag)/v,(s[-1].real-s_b)/10000,
                       s[-1].imag/10000,pcc.real/10000,pcc.imag/10000]
        return residual,s,i,point
    solution=root(lambda x:equations(x)[0],[v,v,v-.6,-.4,0,v-3],tol=1e-11)
    residual,s,i,vp=equations(solution.x)
    verify=(sum(s)-s_load)-impedance*np.vdot(i,i)
    return s,i,vp,float(abs(verify)),float(np.max(abs(residual)))


def induction_electrical(t,speed):
    """Frozen-speed DFIG electromagnetic poles in flux and current forms."""
    w=2*np.pi*t["frequency_hz"]
    ws=w-t["pole_pairs"]*speed
    m=np.array([[t["stator_ls_h"],t["mutual_l_h"]],[t["mutual_l_h"],t["rotor_lr_h"]]])
    r=np.diag([t["stator_rs_ohm"],t["rotor_rr_ohm"]])
    j=1j*np.diag([w,ws])
    f=-r@np.linalg.inv(m)-j
    c=np.linalg.solve(m,-r-j@m)
    return np.linalg.eigvals(f),np.linalg.eigvals(c)
