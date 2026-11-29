import numpy as np

from scipy.linalg import expm

def linear_event_trace(edges, matrices, initial, rate, values, subdivisions=32):
    state = np.r_[initial, 1.]
    rows = [[edges[0]/rate, *values(state[:-1], 0)]]
    for i, (start, stop) in enumerate(zip(edges[:-1], edges[1:])):
        update = expm(matrices[i]*(stop-start)/(rate*subdivisions))
        for step in range(1, subdivisions+1):
            state = update @ state
            t = start+(stop-start)*step/subdivisions
            rows.append([t/rate, *values(state[:-1], i)])
    return np.asarray(rows)

def tap_schedule(angles, delay):
    change=[0.,.5]
    alpha=np.asarray(angles)/360
    times=np.unique(np.r_[change,.25-alpha,.25+alpha,.75-alpha,.75+alpha] % 1)
    edges=np.unique(np.r_[0.,1., np.round((times+delay)%1,14)])
    return edges

def tap_pair(angle, angles, delay):
    x=(angle-delay)%1
    half=x>=.5
    rel=x-.5*half
    levels=len(angles)
    phase_dist=np.abs(rel-.25)
    on=int(np.count_nonzero(np.asarray(angles)/360 > phase_dist))
    pair=(levels,levels-on) if rel<.25 else (on,0)
    return (levels-pair[0],levels-pair[1]) if half else pair

def span(pair,n):
    pos,neg=pair
    j=np.arange(n)
    return (pos>j).astype(float)-(neg>j).astype(float)

def ml_dab_sim(p,c,skew=0.):
    a,b=c["a"],c["b"]
    na,nb=len(a),len(b)
    delay=c["phase"]/360
    cuts=np.unique(np.round(np.r_[tap_schedule(a,0),tap_schedule(b,delay),.5],14))
    states=[(tap_pair(x,a,0),tap_pair(x,b,delay)) for x in (cuts[:-1]+cuts[1:])/2]
    fas=np.array([span(aa,na) for aa,_ in states])
    fbs=np.array([span(bb,nb) for _,bb in states])
    va=np.full(na,c["Va"]/na); vb=np.full(nb,c["Vb"]/nb)
    if na>1:
        va[0]*=1+skew
        va[-1]-=c["Va"]/na*skew
    if nb>1:
        vb[0]*=1-skew
        vb[-1]+=c["Vb"]/nb*skew
    L,Rin,Rout,Ca,Cb,fs=p["L"],p["source_R"],c["R"],c["Ca"],c["Cb"],c["fs"]
    dv=fas@va-fbs@vb
    current0=-np.sum((np.minimum(cuts[1:],.5)-np.minimum(cuts[:-1],.5))*dv)/(2*L*fs)
    ix=slice(1,1+na); jx=slice(1+na,-1)
    stamps=[]
    for ua,ub in zip(fas,fbs):
        z=np.zeros((na+nb+2,na+nb+2))
        z[0,ix]=ua/L; z[0,jx]=-ub/L
        z[ix,0]=-ua/Ca; z[ix,ix]=-1/(Rin*Ca); z[ix,-1]=c["Va"]/(Rin*Ca)
        z[jx,0]=ub/Cb; z[jx,jx]=-1/(Rout*Cb)
        stamps.append(z)
    initial=np.r_[current0,va,vb]
    trace=linear_event_trace(cuts,stamps,initial,fs,lambda x,k:[x[0],fas[k]@x[ix],
                             fbs[k]@x[1+na:],np.sum(x[1+na:]),np.sum(x[ix])])
    t=trace[:,0]; terminal=trace[:,4]
    metrics=[np.ptp(trace[:,1])/2,fs*np.trapezoid(terminal,t), np.max(abs(trace[:,2])),
             fs*np.trapezoid(terminal**2/Rout,t)]
    return {"initial":initial,"metrics_A_V_V_W":metrics,
            "tap_starts_pu":cuts[:-1],"tap_pairs":states},trace

def ml_dab_study(q):
    p=q["frozen_inputs"]
    checks={}; traces={}; values={}; sensitivity={}
    for c in p["cases"]:
        name=c["id"]
        row,traces[name]=ml_dab_sim(p,c)
        checks[name]=row
        values[name]=np.asarray(row["metrics_A_V_V_W"])[[0,1,3]]
        sensitivity[name]=[
            {"initial_first_last_capacitor_skew":skew,"metrics_A_V_V_W":ml_dab_sim(p,c,skew)[0]["metrics_A_V_V_W"]}
            for skew in [-.05,0,.05]
        ]
    return values, checks, sensitivity, {}, traces
