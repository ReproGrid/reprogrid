"""Linearized original nine-node AC network and its two DC links."""
import numpy as np


def matrix(p,x,machine,Xm):
    K=np.zeros((9,9))
    phases=[0,1,2,3,4]
    passive=[5,6,7,8]
    reactances=[machine]*3+[x]*4+[Xm]
    for (a,b),l in zip(p["edges"],reactances):
        edge=np.zeros(9);edge[[a,b]]=[1,-1]
        K+=np.outer(edge,edge)/l
    Kdd=K[np.ix_(passive,passive)]
    Y=K[np.ix_(phases,phases)]-K[np.ix_(phases,passive)]@np.linalg.solve(Kdd,K[np.ix_(passive,phases)])
    return K,Y


def system(p,study,scenario,x,kp,bus):
    machine=2*p["grid_transformer_L_ref6"]*p["S_base_MW"]/p["grid_transformer_rating_ref6_MVA"]
    Yfull,K=matrix(p,x,machine,study["msc_x"])
    passive=[5,6,7,8]
    load = np.zeros(9)
    load[bus]=1
    term=-Yfull[:5,5:]@np.linalg.solve(Yfull[5:,5:],load[5:])
    source=np.array(study["kw_curtailed"],dtype=float)
    if scenario=="B":
        source[0]=p["kw_pv_mpp"]
    if scenario=="C":
        source[1:]=[p["kw_gsc_wt_mpp"],p["kw_msc_wt_mpp"]]
    pv=source[0]/p["kpv"] if scenario!="B" else 0
    wt=source[2]/(source[1]*p["kwt"]) if scenario!="C" else 0
    c_pv=p["PV_C_ref6"]*p["reference_module_count"]*p["PV_Vdc_ref6"]**2/(p["S_base_MW"]*1e6)
    c_wt=p["WT_C_ref8"]*p["WT_count"]*p["WT_Vdc_ref8"]**2/(p["S_base_MW"]*1e6)
    m_wt=p["WT_J_ref8"]*p["WT_count"]*p["WT_omega_ref8"]**2/(p["S_base_MW"]*1e6)
    w=2*np.pi*p["f_base"]
    def base(xd,power):
        phase=xd[:5]
        wg,ww,Vp,Vw,gov=xd[5:]
        P=K@phase+term*power
        pv_power=-pv*Vp
        wt_power=-wt*ww
        dvp=(pv_power-P[1])/c_pv
        dvw=(-P[2]-P[3])/c_wt
        # WT rotor node injects positive mechanical increment through the MSC.
        return np.r_[w*np.r_[wg,kp*dvp+source[0]*Vp,kp*dvw+source[1]*Vw,kp*dvw+source[2]*Vw,ww],
                     (gov-P[0])/(2*p["SG_H_ref6"]),(wt_power-P[4])/m_wt,dvp,dvw,
                     (-wg/p["ksg"]-gov)/p["SG_tg_ref6"]]
    n=10
    A=np.column_stack([base(a,0) for a in np.eye(n)])
    B=base(np.zeros(n),1)
    # Return derivative, outputs and both physical network matrices.
    def output(states,step):
        omega_s,omega_w,vp,vw,pg=states[5:]
        ef=base(states,step)
        return [omega_s*p["f_base"],pg,-pv*vp,-wt*omega_w,vp,vw,ef[2]/w*p["f_base"]]
    return A,B,base,output,K,Yfull,term
