"""Original Fig. 1 converter and ERA from independent d/q events."""
import numpy as np



J=np.array([[0,-1],[1,0]])


def circuit(t,opts,rg,xg,pickoff="bridge"):
    il=np.array(opts["original_current_pu"])
    vp=np.array([opts["nominal_pcc_magnitude_pu"],0])
    rl,xl=t["filter_r_pu"],t["filter_x_pu"]
    vg0=vp-(rg*np.eye(2)+xg*J)@il
    vt0=vp+(rl*np.eye(2)+xl*J)@il
    rt=rg+rl
    xt=xg+xl
    share=xg/xt
    wb=2*np.pi*t["base_hz"]
    kp,ki=t["current_pi"]
    kpo,kio=t["outer_pi"]
    kpp,kip=t["pll_pi"]

    def equation(x,vg):
        i=x[:2]
        vdc,zdc,zac,zid,ziq,angle,zpll=x[2:]
        local_i=i-(J@il)*angle
        local_vg=vg-(J@vg0)*angle
        pcc_offset=(1-share)*local_vg+(rg-share*rt)*local_i
        id_ref=kpo*vdc+kio*zdc
        ed=id_ref-local_i[0]
        wd=kp*ed+ki*zid-xl*local_i[1]
        vd=(pcc_offset[0]+share*wd)/(1-share)
        eq=kpo*vd-kio*zac-local_i[1]
        wq=kp*eq+ki*ziq+xl*local_i[0]
        local_vt=np.array([wd+vd,wq])
        pccq=pcc_offset[1]+share*local_vt[1]
        bridge=local_vt+(J@vt0)*angle
        di=wb/xt*(bridge-vg-rt*i-xt*(J@i))
        p=vt0@i+il@bridge
        if pickoff=="pcc":
            pcc=np.array([vd,pccq])+(J@vp)*angle
            p=vp@i+il@pcc
        return np.r_[di,-p/t["dc_time_constant_s"],vdc,-vd,ed,eq,kpp*pccq+kip*zpll,pccq]
    a=np.column_stack([equation(x,np.zeros(2)) for x in np.eye(9)])
    b=np.column_stack([equation(np.zeros(9),x) for x in np.eye(2)])
    return a,b,-np.eye(9)[:2]


