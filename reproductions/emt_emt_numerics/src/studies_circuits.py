import numpy as np

from model_library.emt_integration import exact_affine, linear_step

def halfbridge_trial(p,h,method,exact_edges):
    V,fs,d,L,C,R,Ron=(p[k] for k in ("halfbridge_dc_V","halfbridge_carrier_Hz","halfbridge_duty",
              "halfbridge_L_H","halfbridge_C_F","halfbridge_load_R_ohm","halfbridge_Ron_ohm"))
    A=np.array([[-Ron/L,-1/L],[1/C,-1/(R*C)]])
    B=np.array([1/L,0.])
    times=np.arange(round(p["halfbridge_end_s"]/h)+1)*h
    switch_times=np.arange(np.ceil(times[-1]*fs)+1)[:,None]/fs
    cuts=(switch_times+np.array([0,d/fs])).ravel()
    x=np.array([0.,p["halfbridge_C_initial_V"]])
    rows=[np.r_[0.,x]]
    for t_now,t_next in zip(times[:-1],times[1:]):
        inside=cuts[(cuts>t_now+1e-14)&(cuts<t_next-1e-14)]
        if not exact_edges:
            inside=inside[:0]
        visited=np.r_[t_now,inside,t_next]
        for left,right in zip(visited[:-1],visited[1:]):
            phase=np.remainder(fs*(left+right)/2,1.)
            if not exact_edges:
                phase=np.remainder(left*fs+1e-12,1.)
            gate=V if phase<d else 0.
            if method=="exact":
                x=exact_affine(A,B,gate,right-left,x)
            else:
                x=linear_step(A,lambda _:B*gate,x,right-left,method)
        rows.append(np.r_[t_next,x])
    return np.array(rows)
