"""Four-module original ring circuit, with QSL and dynamic RL line options."""
import numpy as np


def circuit(c,available,rload,mode="rl",scale=1):
    t=c["tables_1_3"]
    b=np.zeros((4,4))
    for k,(i,j,r,l) in enumerate(t["lines"]):
        b[i,k]=1
        b[j,k]=-1
    r=np.array([x[2] for x in t["lines"]])
    l=scale*np.array([x[3] for x in t["lines"]])
    on=np.isin(np.arange(4),available)
    kc1,kc2,kc3=t["kc"]
    kv1,kv2,kv3=t["kv"]
    gl=1/rload if rload else 0
    def rhs(x,ref,load):
        v,ic,xi,iv,zeta=x[:20].reshape(5,4)
        if mode=="rl":
            il=x[20:]*on
            dil=np.where(on,(b.T@v-r*il)/l,-r*x[20:]/l)
        else:
            il=on*(b.T@v)/r
            dil=np.empty(0)
        dv=(ic+iv-gl*v-load-b@il)/t["c_f"]
        dic=((kc1-1)*v+(kc2-t["rc_ohm"])*ic+kc3*xi)/t["lc_h"]
        div=((kv1-1)*v+(kv2-t["rv_ohm"])*iv+kv3*zeta)/t["lv_h"]
        return np.r_[dv,dic,ref[0]-ic,div,ref[1]-v,dil]
    return rhs,b,r,l,on


def matrices(c,available,rload,mode="rl",scale=1):
    rhs,b,r,l,on=circuit(c,available,rload,mode,scale)
    n=24 if mode=="rl" else 20
    m=np.column_stack([rhs(x,np.zeros((2,4)),np.zeros(4)) for x in np.eye(n)])
    return rhs,m,b,r,l,on


def exact_equilibrium(c,rload,reference,load,b,r,on):
    """Independently compute voltages, line flows and both integral states."""
    t=c["tables_1_3"]
    ic,v=reference
    il=on*(b.T@v)/r
    iv=load+(v/rload if rload else 0)+b@il-ic
    kc1,kc2,kc3=t["kc"]
    kv1,kv2,kv3=t["kv"]
    xi=((1-kc1)*v+(t["rc_ohm"]-kc2)*ic)/kc3
    zeta=((1-kv1)*v+(t["rv_ohm"]-kv2)*iv)/kv3
    return np.r_[v,ic,xi,iv,zeta,il]
