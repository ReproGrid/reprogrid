"""Block algebra and exact sampled physical plant for the LCL damping design."""
import numpy as np
from numpy.polynomial import Polynomial
from scipy.linalg import expm


def source_loops(p,l1=None,lt=None,c=None,r1=None):
    l1=p["l1_h"] if l1 is None else l1
    lt=p["lt_h"] if lt is None else lt
    c=p["c_f"] if c is None else c
    nominal,c_assumed,l2e=p["l1_h"],p["c_f"],p["lt_h"]
    rr,r2,r3=p["damping_gain"]
    r1=rr if r1 is None else r1
    s = Polynomial([0.,1.])
    de=1+1.5*s/p["f_sw_hz"]
    f1,f2 = nominal*s+r3,c_assumed*s+r2
    f3=f1*f2+1
    inner_den=de*l1*s+r3
    middle_den=de*(s*s*l1*c+1)+r3*c*s+r2*f1
    plant = s*(l1+lt)+s**3*l1*lt*c
    full_den=de*plant+r1*f3+r2*f1*s*lt+r3*(1+s*s*c*lt)
    return [(f1,inner_den),(f3,middle_den),(f3*(l2e*s+r1)+f1,full_den)]


def expanded_eq12(p,l1,lt,c,r1):
    l1e,l2e,ce=p["l1_h"],p["lt_h"],p["c_f"]
    _,r2,r3=p["damping_gain"]
    t=1.5/p["f_sw_hz"]
    num=[r1*r2*r3+r1+r3,
         r2*r3*l2e+r1*r2*l1e+r1*r3*ce+l1e+l2e,
         r3*ce*l2e+r2*l1e*l2e+r1*ce*l1e,ce*l1e*l2e]
    den=[num[0],
         r1*r2*l1e+r1*r3*ce+r2*r3*lt+l1+lt,
         r3*c*lt+r2*lt*l1e+r1*ce*l1e+t*(l1+lt),
         c*l1*lt,t*c*l1*lt]
    return np.array(num),np.array(den)


def sampled(p,l1,lt,c,delay,resistance=True,backward_difference=False):
    r,rp=(p["r1_phys_ohm"],p["r2_phys_ohm"]) if resistance else (0.,0.)
    r1,r2,r3=p["damping_gain"]
    a=np.array([[-r/l1,-1/l1,0],[1/c,0,-1/c],[0,1/lt,-rp/lt]])
    b=np.array([1/l1,0,0])
    model=p["l1_h"]*a+r3*np.eye(3)
    cf=p["c_f"]*a+r2*np.eye(3)
    h=(np.eye(3)+model@cf)[2]
    gain=-(r1*h+r2*model[1]+np.array([r3,0,0]))
    augmented=np.zeros((4,4))
    augmented[:3,:3],augmented[:3,3]=a,b
    zoh=expm(augmented/p["f_sw_hz"])
    if backward_difference:
        d=Polynomial([1,-1])*p["f_sw_hz"]
        f=p["l1_h"]*d+r3
        h=f*(p["c_f"]*d+r2)+1
        delayed_feedback=np.zeros((3,3))
        delayed_feedback[:,2]=-r1*h.coef
        delayed_feedback[:2,1]=-r2*f.coef
        delayed_feedback[0,0]=-r3
        mat=np.zeros((10,10))
        mat[:3,:3],mat[:3,9]=zoh[:3,:3],zoh[:3,3]
        mat[3:9,:6]=np.eye(6)
        mat[9,:9]=delayed_feedback.ravel()
    elif delay:
        mat=zoh.copy()
        mat[3,:3],mat[3,3]=gain,0
    else:
        mat=zoh[:3,:3]+np.outer(zoh[:3,3],gain)
    return np.linalg.eigvals(mat)
