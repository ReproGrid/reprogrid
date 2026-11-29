import numpy as np

def fb_pwm_level(d,carrier):
    return (carrier<(1+d)/2).astype(int)-(carrier<(1-d)/2).astype(int)

def insertions(N,depth,cosine,k):
    return N*(k+depth*cosine*np.array([-1,1]))/(k+1)

def split_insertions(indices,N,mode):
    rounded=np.floor(indices)
    if mode=="OCC":
        small=np.argmin(indices)
        if indices[small]<=N-1:
            rounded[small]=np.ceil(indices[small])
    return rounded.astype(int),indices-rounded

def arm_gate_weights(voltages,current,integer,remainder,carrier):
    """Select fully inserted cells and at most one PWM cell per arm."""
    order=np.argsort(voltages)
    if current*integer<0:
        order=order[::-1]
    gate=np.zeros(len(voltages),dtype=int)
    nc=abs(integer)
    gate[order[:nc]]=np.sign(integer)
    if nc<len(order) and abs(remainder)>1e-13:
        pwm_cell=order[-1] if integer*remainder<0 else order[nc]
        if integer==0 and current*remainder<0:
            pwm_cell=order[-1]
        gate[pwm_cell]=fb_pwm_level(remainder,np.asarray(carrier))
    return gate
